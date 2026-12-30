"""Render the model trace as a same-scale PNG and silent H.264 clip. Requires Pillow 11+ and FFmpeg."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from PIL import Image,ImageDraw,ImageFont
from compact import search
from compact_model import require

W,H=1280,800
BG="#0C2124"
FG="#F1F6F2"
PINK="#FF97A7"
MINT="#97F5C6"
MUTED="#BBD2D0"


def draw(model,base,candidate,placed,route,caption,eligible):
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    def text(x,y,value,size=21,colour=FG):
        d.text((x,y),value,font=ImageFont.load_default(size=size),fill=colour,anchor="lm")
    text(42,49,"PCB   /   Same-scale comparison",34)
    text(795,49,"2D MODEL ONLY   /   FIT NOT VERIFIED",22,PINK)
    text(42,101,"Reference outline (re-routed)",24,MUTED)
    text(680,101,"Search candidate" if eligible else "Unsuccessful attempt",24,MINT if eligible else PINK)
    scale=min(min(525/(r["rect"][2]-r["rect"][0]),380/(r["rect"][3]-r["rect"][1]))
              for r in (base,candidate))
    for col,run in enumerate([base,candidate]):
        x0,y0,x1,y1=run["rect"]
        w,h=x1-x0,y1-y0
        def pos(pair):
            return (round(316+638*col+scale*(pair[0]-x0-w/2)),round(539+scale*(pair[1]-y1)))
        d.rectangle((pos((x0,y0)),pos((x1,y1))),fill="#155059",outline="#B5CFCB",width=2)
        for obstacle in model["keepouts"]:
            a,b,c,e=obstacle["rect"]
            if min(c,x1)>max(a,x0) and min(e,y1)>max(b,y0):
                d.rectangle((pos((max(a,x0),max(b,y0))),pos((min(c,x1),min(e,y1)))),fill="#673C4B")
        for ref,(x,y) in (placed if col else run["positions"]).items():
            part=model["parts"][ref]
            u,v=part["size"]
            d.rectangle((pos((x-u/2,y-v/2)),pos((x+u/2,y+v/2))),fill="#203137",
                        outline="#FFBE80" if part["lock"]=="move" else MINT,width=2)
            for pad in part["pads"].values():
                dx,dy=pad["offset"]
                px,py=pos((x+dx,y+dy))
                r=max(2,min(pad["size"])*scale/2)
                d.ellipse((px-r,py-r,px+r,py+r),fill="#F8CE77")
        frame=route if col else run["route_history"][-1]
        for wire in frame["tracks"]:
            d.line((pos(wire["a"]),pos(wire["b"])),fill=("#FEBC81" if wire["layer"]=="F.Cu" else "#90D7FF"),
                   width=max(2,round(wire["width"]*scale)))
        for via in frame["vias"]:
            x,y=pos(via["at"]);r=max(3,scale*via["diameter"]/2)
            d.ellipse((x-r,y-r,x+r,y+r),fill=BG,outline=FG,width=2)
        for hit in frame["conflicts"]:
            x,y=pos(hit["at"]);d.ellipse((x-10,y-10,x+10,y+10),outline=PINK,width=4)
        if frame["phase"]!="before":
            for gap in frame["unrouted"]:
                for key in ("from","to"):
                    x,y=pos(run["pads"][gap[key]]["at"])
                    d.line((x-7,y-7,x+7,y+7),PINK,3)
                    d.line((x-7,y+7,x+7,y-7),PINK,3)
        left=42+col*638
        text(left,585,f'{w:g} x {h:g} mm     {run["area_mm2"]:g} mm^2',27)
        text(left,630,f'Open: {len(frame["unrouted"])}   Conflicts: {len(frame["conflicts"])}   Vias: {len(frame["vias"])}',
             20,PINK if frame["unrouted"] or frame["conflicts"] else MUTED)
    text(42,700,caption,24,MINT)
    change=candidate["reduction_pct"]
    text(680,700,f'Area change: {-change:+.2f}%' if eligible else "No routed solution in this search",23,MINT if eligible else PINK)
    text(42,757,"Orange: front    Blue: back    Red: open / conflict    Dark red: projected keepout",19,MUTED)
    return im


def render(model_path,trace_path,directory,allow_interface_moves=False):
    require(model_path.stat().st_size<=4*1024**2,"model exceeds the search limit")
    raw=model_path.read_bytes()
    result=json.loads(trace_path.read_text(encoding="utf-8"))
    require(result["input_sha256"]==hashlib.sha256(raw).hexdigest(),"model hash mismatch")
    require(result==search(raw,allow_interface_moves),"trace is not reproducible")
    model=json.loads(raw)
    valid=[r for r in result["runs"] if r["route_history"]]
    require(valid,"no placed model to render")
    base=[r for r in valid if r["outline"]==result["baseline"]]
    require(base,"reference placement unavailable; comparison withheld")
    base=min(base,key=lambda r:(r["status"]!="routed_model", r["route_history"][-1]["wire_mm"]))
    idx=result["best_index"]
    target=result["runs"][idx] if idx is not None else min(valid,key=lambda r:r["area_mm2"])
    frames=target["route_history"]
    history=[(p["positions"],frames[0],f'Placement    /    step {p["step"]}') for p in target["placement_history"]]
    history.extend((target["positions"],s,f'Routing    /    pass {s["attempt"]}    /    toll {s["toll"]}') for s in frames[1:])
    directory.mkdir(parents=True,exist_ok=False)
    video=directory/"routing.mp4"
    command=["ffmpeg","-nostdin","-v","error","-n","-f","rawvideo","-s",f"{W}x{H}",
             "-pix_fmt","rgb24","-r","24","-i","pipe:0","-an","-pix_fmt","yuv420p",
             "-c:v","libx264","-threads","2","-crf","19","-movflags","+faststart",str(video)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for i,(positions,frame,title) in enumerate(history):
            im=draw(model,base,target,positions,frame,title,idx is not None)
            count=6 if frame["phase"]=="before" else 20
            if i==len(history)-1:
                im.save(directory/"comparison.png")
                count+=48
            body=im.tobytes()
            for _ in range(count):
                proc.stdin.write(body)
        proc.stdin.close()
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode,command)
    streams=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(video)]))["streams"]
    require(len(streams)==1 and streams[0]["codec_name"]=="h264","expected a silent H.264 video")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(video),"-f","null","-"],check=True)
    print("Visualized a model trace; no assembly verdict.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model",type=Path)
    parser.add_argument("trace",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--allow-interface-moves",action="store_true")
    args=parser.parse_args()
    render(args.model,args.trace,args.out,args.allow_interface_moves)
