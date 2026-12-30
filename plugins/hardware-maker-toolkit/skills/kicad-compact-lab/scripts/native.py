"""Compare same-circuit KiCad copies. Never authorize an assembly or edit a source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(board):
    require(board.suffix == ".kicad_pcb" and not board.is_symlink(), "expected a local .kicad_pcb")
    for ext in (".kicad_pcb", ".kicad_sch", ".kicad_pro"):
        require(board.with_suffix(ext).is_file(), f"missing {board.with_suffix(ext).name}")
    files = {}
    for path in board.parent.rglob("*"):
        if ".git" in path.relative_to(board.parent).parts:
            continue
        require(not path.is_symlink(), f"unresolved link: {path.name}")
        if path.suffix in {".kicad_pcb", ".kicad_sch", ".kicad_pro", ".kicad_dru",
                            ".kicad_mod", ".kicad_sym", ".kicad_wks", ".lib", ".dcm"} or path.name in {
                                "fp-lib-table", "sym-lib-table"}:
            require(path.is_file(), f"invalid entry: {path.name}")
            files[str(path.relative_to(board.parent))] = digest(path)
    return files


def check(board, dest):
    original = inventory(board)
    dest.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name, expected in original.items():
            to = work / name
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(board.parent / name, to)
            require(digest(to) == expected, f"copy changed: {name}")
        stem = board.stem
        results = {}

        def run(label, args, codes=(0,)):
            command = ["kicad-cli", *args]
            proc = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=240)
            results[label] = dict(args=command, code=proc.returncode,
                                  stdout=proc.stdout.replace(tmp, "<copy>"), stderr=proc.stderr.replace(tmp, "<copy>"))
            (dest / "commands.json").write_text(json.dumps(results, ensure_ascii=False, indent=2),encoding="utf-8")
            require(proc.returncode in codes, f"{label} failed: {proc.returncode}, see commands.json")
            return proc.stdout

        version = run("version", ["version"]).strip()
        for label, cmd in [("erc", ["sch", "erc"]), ("drc", ["pcb", "drc"]),
                           ("netlist", ["sch", "export", "netlist"])]:
            helptext = run(label + "-help", cmd + ["--help"])
            if label == "netlist":
                options = ["--format", "kicadxml"]
                filename = "pins.net"
            else:
                options = ["--format","json","--severity-all","--exit-code-violations"]
                if label == "drc":
                    options += ["--schematic-parity","--refill-zones"]
                filename = label + ".json"
            require(all(f in helptext for f in options if f.startswith("--")), f"unsupported KiCad CLI: {label}")
            source = board.name if label == "drc" else stem + ".kicad_sch"
            if label == "drc":
                saved_flags = [flag for flag in options if flag != "--refill-zones"]
                run("saved", cmd + saved_flags + ["-o", "saved.json", source], (0,5))
                shutil.copyfile(work / "saved.json", dest / "saved.json")
            run(label, cmd + options + ["-o", filename, source], (0,) if label == "netlist" else (0,5))
            report = work / filename
            require(report.is_file() and report.stat().st_size, f"missing {filename}")
            shutil.copyfile(report, dest / filename)
        require(original == inventory(board), "original files changed")
        require(original == inventory(work / board.name), "checked files changed")
        xml = ET.parse(dest / "pins.net")
        endpoints = {}
        for net in xml.findall("./nets/net"):
            key = net.attrib["name"]
            require(key not in endpoints, "ambiguous repeated net name")
            pins = sorted([n.attrib["ref"], n.attrib["pin"]] for n in net.findall("node"))
            require(pins, f"empty net: {key}")
            endpoints[key] = pins
        parts = sorted([n.attrib["ref"], n.findtext("value"), n.findtext("footprint"),
                        n.find("sheetpath").attrib["names"]] for n in xml.findall("./components/comp"))
        require(parts and endpoints, "empty native netlist")
        saved, drc, erc = (json.loads((dest / n).read_text(encoding="utf-8")) for n in ("saved.json","drc.json","erc.json"))
        for r in (saved,drc,erc):
            require(set(r["included_severities"]) == {"error","exclusion","warning"}, "missing severity")
            require(isinstance(r["ignored_checks"],list), "invalid ignored checks")
        require(saved["source"] == drc["source"] == board.name and erc["source"] == stem + ".kicad_sch","wrong report input")
        require(saved["ignored_checks"] == drc["ignored_checks"], "DRC ignore set changed")
        require(erc["sheets"], "missing ERC sheets")
        issues = dict(saved_unconnected=len(saved["unconnected_items"]), saved_parity=len(saved["schematic_parity"]),
                      saved_drc=len(saved["violations"]), unconnected=len(drc["unconnected_items"]), parity=len(drc["schematic_parity"]),
                      drc=len(drc["violations"]),erc=sum(len(s["violations"]) for s in erc["sheets"]))
        exports = {n:digest(dest / n) for n in ("saved.json","drc.json","erc.json","pins.net","commands.json")}
        rules = {k:v for k,v in original.items() if k.endswith((".kicad_pro",".kicad_dru"))}
        return dict(input=original, board=board.name, rules=rules, version=version, parts=parts,
                    endpoints=endpoints,issues=issues, ignored=[r["ignored_checks"] for r in (drc,erc)],
                    exits=[results[t]["code"] for t in ("saved","drc","erc")], outputs=exports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original",type=Path)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    out=args.output.resolve()
    boards=(args.original,args.candidate)
    require(all(x.parent.resolve() not in (out,*out.parents) for x in boards),"output must be outside both projects")
    require(boards[0].name==boards[1].name and boards[0].resolve()!=boards[1].resolve(),
            "use separate directories and the same project name")
    out.mkdir(parents=True,exist_ok=False)
    a,b=(check(p,out/k) for p,k in zip(boards,("reference","candidate")))
    differences=[k for k in ("parts","endpoints","version","rules","ignored") if a[k]!=b[k]]
    status="hold" if differences or any(b["issues"].values()) or any(b["exits"]) else "native_only"
    result=dict(reference=a,candidate=b,differences=differences,status=status,overall="not_assessed",
                pending="Independent requirements, footprint/board geometry, ignored checks, assembly, enclosure and physical verification.")
    (out / "comparison.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(status,b["issues"],"differences:",differences,"ignored:",[len(t) for t in b["ignored"]])
    return 3 if status=="hold" else 0


if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,KeyError,TypeError,AttributeError,ET.ParseError,OSError,subprocess.TimeoutExpired) as e:
        sys.exit(f"native: {e}")
