"""Inspect a tracked point around a proposed cut. Local CSV, zero-based frames.
frame,x,y[,size] in consistent screen units. The specified frame is the first
frame after the cut. A local velocity estimate is not a judgment of quality.
"""
import argparse
import csv
import json
import math

def read_track(path):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not {"frame", "x", "y"} <= set(reader.fieldnames or []):
            raise ValueError("Expected header frame,x,y or frame,x,y,size")
        fields = ["x", "y"] + (["size"] if "size" in reader.fieldnames else [])
        for row in reader:
            i = int(row["frame"])
            point = [float(row[k]) for k in fields]
            if i < 0 or i in rows or not all(map(math.isfinite, point)):
                raise ValueError("Need unique nonnegative frames and finite measurements")
            if len(point) == 3 and point[2] <= 0:
                raise ValueError("Size must be positive")
            rows[i] = point
    return rows

def velocity(points):
    # Linear regression on evenly spaced frames on each side, excluding the seam.
    ts = [i - (len(points)-1)/2 for i in range(len(points))]
    denom = sum(t*t for t in ts)
    return [sum(x*t for x,t in zip(col,ts))/denom for col in zip(*points)]

def examine(rows, cut, span):
    ids = range(cut-span, cut+span)
    missing = [i for i in ids if i not in rows]
    if missing:
        raise ValueError(f"Missing samples near {cut}, first missing frame {missing[0]}")
    left = velocity([rows[i] for i in range(cut-span,cut)])
    right = velocity([rows[i] for i in range(cut,cut+span)])
    step = [b-a for a,b in zip(rows[cut-1],rows[cut])]
    err = [s-(a+b)/2 for a,b,s in zip(left,right,step)]
    length = lambda v: math.hypot(v[0],v[1])
    a,b = length(left),length(right)
    deg = None
    if min(a,b)>1e-8:
        cos = (left[0]*right[0]+left[1]*right[1])/(a*b)
        deg = round(math.degrees(math.acos(min(1,max(-1,cos)))),2)
    pair = lambda v: [round(x,4) for x in v[:2]]
    result = dict(frame=cut, velocity_in=pair(left), velocity_out=pair(right),
                  step_xy=pair(step), speed_in=round(a,4), speed_out=round(b,4),
                  turn_degrees=deg, step_error=round(length(err),4))
    if len(step)>2:
        result["size"] = dict(rate_in=round(left[2],4),rate_out=round(right[2],4),
                              step=round(step[2],4),step_error=round(abs(err[2]),4))
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    p.add_argument("frames",type=int,nargs="+")
    p.add_argument("--span",type=int,default=4,help="samples on each side (2 to 120)")
    args=p.parse_args()
    if not 2<=args.span<=120:
        p.error("span must be between 2 and 120")
    try:
        data=read_track(args.csv)
        out=[examine(data,i,args.span) for i in args.frames]
        print(json.dumps(out,indent=2,allow_nan=False))
    except (OSError,ValueError,TypeError,OverflowError,csv.Error) as e:
        p.error(str(e))

if __name__=="__main__":
    main()
