"""Round and remeasure a corridor candidate in FreeCAD's Python runtime."""
import argparse
from itertools import combinations
from pathlib import Path
import hashlib
import json
import math

import FreeCAD as App
import Part
import Import
from corridor import run,require

V=App.Vector
TOL=.001


def shape(rec):
    pts=[V(*p) for p in rec['vertices']]
    r=rec['bend_mm']
    edges=[]
    cur=pts[0]
    def unit(v):
        return v/v.Length
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u,v=unit(b-a),unit(c-b)
        x,y=b-u*r,b+v*r
        if (x-cur).Length>1.e-8:
            edges.append(Part.makeLine(cur,x))
        centre=x+v*r
        mid=centre+(u-v)*(r/math.sqrt(2))
        edges.append(Part.Arc(x,mid,y).toShape())
        cur=y
    edges.append(Part.makeLine(cur,pts[-1]))
    axis=Part.Wire(edges)
    require(axis.isValid() and abs(axis.Length-rec['length_mm'])<TOL,'rounded length mismatch')
    ring=Part.Wire([Part.makeCircle(rec['radius_mm'],pts[0],unit(pts[1]-pts[0]))])
    s=axis.makePipeShell([ring],True,False)
    require(s.isValid() and len(s.Solids)==1,'invalid sweep')
    require(abs(s.Volume/(math.pi*rec['radius_mm']**2*axis.Length)-1)<1.e-5,'volume mismatch')
    return s


def signature(s):
    b=s.optimalBoundingBox(False,False)
    return (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax,s.Volume)


def match(shapes,solids):
    pool=list(solids)
    require(len(shapes)==len(pool),'wrong solid count')
    for s in shapes:
        expected=signature(s)
        def same(q):
            vals=signature(q)
            return max(abs(x-y) for x,y in zip(vals[:6],expected[:6]))<TOL and abs(vals[-1]/expected[-1]-1)<1.e-5
        indices=[j for j,o in enumerate(pool) if o.isValid() and same(o)]
        require(len(indices)==1,'ambiguous or changed shape on reimport')
        pool.pop(indices[0])


def export(model,plan,folder):
    result=json.loads(plan.read_bytes())
    previous=run(model)
    require(previous['status']=='candidate' and result==json.loads(json.dumps(previous)),
            'no complete, reproducible candidate for this input')
    m=json.loads(model.read_bytes())
    gaps={x['id']:x['gap'] for x in m['cables']}
    cables={r['id']:shape(r) for r in result['routes']}
    distances=[]
    def verify(n,k,a,b,g):
        d=a.distToShape(b)[0]
        q=a.common(b)
        require(q.isValid() and q.Volume<1.e-6 and d>=g, f'clearance violation: {n}/{k}: {d} mm')
        distances.append(dict(pair=[n,k],mm=d,required=g))
    for ob in m['keepouts']:
        lo,hi=ob['box']
        ref=Part.makeBox(*(b-a for a,b in zip(lo,hi)),V(*lo))
        for n,a in cables.items():
            verify(n,ob['id'],a,ref,gaps[n])
    for n,k in combinations(cables,2):
        verify(n,k,cables[n],cables[k],max(gaps[n],gaps[k]))
    folder.mkdir(exist_ok=False)
    fc,step=folder/'routing.FCStd',folder/'routing.step'
    doc=App.newDocument('HarnessStudy')
    try:
        group=doc.addObject('App::Part','UnverifiedRouting')
        for n,s in cables.items():
            item=doc.addObject('Part::Feature','Sleeve')
            item.Label=n
            item.Shape=s
            group.addObject(item)
        doc.recompute()
        doc.saveAs(str(fc))
    finally:
        App.closeDocument(doc.Name)
    doc=App.openDocument(str(fc))
    try:
        doc.recompute()
        group=doc.getObject('UnverifiedRouting')
        match(cables.values(),[o.Shape for o in group.Group])
        Import.export([group],str(step))
    finally:
        App.closeDocument(doc.Name)
    after=Part.read(str(step))
    require(after.isValid(),'invalid STEP')
    match(cables.values(),after.Solids)
    record=dict(status='box-model-only',electrical='unverified',assembly='unverified',units='mm',
                freecad=App.Version()[:3],occt=Part.OCC_VERSION,readback_solids=len(after.Solids),
                distances=distances,model=result['input_sha256'],tolerance_mm=TOL,
                files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (fc,step)})
    (folder/'review.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(record['status'],folder)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('model','plan','folder'):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    export(args.model,args.plan,args.folder)
