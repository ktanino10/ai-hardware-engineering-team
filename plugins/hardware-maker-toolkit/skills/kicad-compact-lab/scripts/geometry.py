"""Independent geometry delta table for KiCad 10 copies. All coordinates in native integer nm."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import tempfile
import pcbnew as k


def pair(v):
    return (v.x,v.y)


def read(path):
    if path.suffix!=".kicad_pcb" or not path.is_file() or path.is_symlink():
        raise ValueError("expected a local working copy of a board")
    raw=path.read_bytes()
    with tempfile.TemporaryDirectory() as tree:
        board=Path(tree)/path.name
        board.write_bytes(raw)
        project=path.with_suffix(".kicad_pro")
        if project.is_symlink() or not project.is_file():
            raise ValueError("expected a local matching project")
        shutil.copyfile(project,board.with_suffix(".kicad_pro"))
        b=k.LoadBoard(str(board))
        components={}
        holes=[]
        copper={}
        edges=[]
        for f in b.GetFootprints():
            name=f.GetReference()
            if name in components or not name:
                raise ValueError("ambiguous footprint reference")
            if any(g.GetLayer()==k.Edge_Cuts for g in f.GraphicalItems()):
                raise ValueError("footprint-defined cutout: inspect natively")
            origin=pair(f.GetPosition())
            pads=[]
            for p in f.Pads():
                at=pair(p.GetPosition())
                rel=tuple(x-y for x,y in zip(at,origin))
                drill=pair(p.GetDrillSize())
                if any(drill):
                    holes.append((name,p.GetNumber(),at,drill,int(p.GetAttribute())))
                pads.append((p.GetNumber(),p.GetNetname(),rel,pair(p.GetSize()),int(p.GetShape()),
                             p.GetOrientationDegrees(),drill,int(p.GetAttribute()),p.GetLayerSet().FmtHex()))
            components[name]=dict(at=origin,locked=f.IsLocked(),angle=f.GetOrientationDegrees(),
                                  back=f.IsFlipped(),lib=f.GetFPIDAsString(),pads=sorted(pads))
        for g in b.GetDrawings():
            if g.GetLayer()!=k.Edge_Cuts:
                continue
            if g.GetShape() not in (k.SHAPE_T_SEGMENT,k.SHAPE_T_RECT,k.SHAPE_T_ARC,k.SHAPE_T_CIRCLE):
                raise ValueError("unsupported outline; inspect natively")
            mid=pair(g.GetArcMid()) if g.GetShape()==k.SHAPE_T_ARC else ()
            edges.append((int(g.GetShape()),pair(g.GetStart()),pair(g.GetEnd()),mid,g.GetWidth()))
        if not edges or not components:
            raise ValueError("missing outline or components")
        for t in b.GetTracks():
            if isinstance(t,k.PCB_VIA):
                item=("via",pair(t.GetPosition()),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),
                      t.GetWidth(t.TopLayer()),t.GetWidth(t.BottomLayer()),t.IsLocked())
            elif type(t) in (k.PCB_TRACK,k.PCB_ARC):
                item=("wire",pair(t.GetStart()),pair(t.GetEnd()),t.GetLayer(),t.GetWidth(),
                      pair(t.GetMid()) if isinstance(t,k.PCB_ARC) else (),t.IsLocked())
            else:
                raise ValueError("unsupported track: inspect natively")
            copper.setdefault(t.GetNetname(),[]).append(item)
        for items in copper.values():
            items.sort()
        return dict(board_sha256=hashlib.sha256(raw).hexdigest(),footprints=components,holes=sorted(holes),
                    edges=sorted(edges),copper=copper,layer_count=b.GetCopperLayerCount(),
                    thickness=b.GetDesignSettings().GetBoardThickness())


def compare(a,b,moves,protected,outline):
    base,new=a["footprints"],b["footprints"]
    if moves-set(base) or protected-set(a["copper"]):
        raise ValueError("unknown movable reference or protected copper net")
    diffs=[]
    for name in sorted(base.keys() | new.keys()):
        before,after=base.get(name),new.get(name)
        if before==after:
            continue
        changed=sorted(k for k in (before or after) if not before or not after or before[k]!=after[k])
        permitted=bool(name in moves and changed==["at"] and not before["locked"])
        diffs.append(dict(ref=name,fields=changed,permitted_translation=permitted))
    tracks=[]
    for net in sorted(a["copper"].keys()|b["copper"].keys()):
        left,right=(Counter(r["copper"].get(net,[])) for r in (a,b))
        if left==right:
            continue
        removed,added=left-right,right-left
        fixed=net in protected or any(t[-1] for t in removed)
        tracks.append(dict(net=net,removed=sum(removed.values()),added=sum(added.values()),fixed_violation=fixed))
    edge_changed=a["edges"]!=b["edges"]
    stop=(any(not d["permitted_translation"] for d in diffs) or any(d["fixed_violation"] for d in tracks)
          or (edge_changed and not outline) or a["thickness"]!=b["thickness"] or a["layer_count"]!=b["layer_count"])
    return dict(status="hold" if stop else "delta_only",overall="not_assessed",unit="nm",
                reference=a,candidate=b,changes=diffs,copper_delta=tracks,outline_changed=edge_changed,
                drill_table_changed=a["holes"]!=b["holes"],protected_nets=sorted(protected),
                review_required="Approved target positions, cutouts, stack-up, zones, rules, keepouts, custom pads, solder, assembly.")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("old",type=Path)
    ap.add_argument("new",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--move",action="append",default=[])
    ap.add_argument("--fixed-net",action="append",default=[])
    ap.add_argument("--outline-change",action="store_true")
    args=ap.parse_args()
    if args.output.suffix!=".json" or args.output.is_symlink():
        ap.error("new JSON output required")
    report=compare(read(args.old),read(args.new),set(args.move),set(args.fixed_net),args.outline_change)
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report["status"],report["changes"],"changed copper nets:",len(report["copper_delta"]))
    raise SystemExit(3 if report["status"]=="hold" else 0)
