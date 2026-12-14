"""Check declared opaque sRGB pairs against unrounded WCAG thresholds. Standard library only."""
import json, re, sys, math
from pathlib import Path

def luminance(value):
    if not isinstance(value, str) or not re.fullmatch(r'#[\da-fA-F]{6}', value, re.ASCII):
        raise ValueError(f'Expected #RRGGBB, got {value!r}')
    def linear(i):
        c = int(value[i:i+2],16) / 255
        return c / 12.92 if c <= .04045 else ((c+.055) / 1.055) ** 2.4
    return sum(w*linear(i) for i,w in zip((1,3,5),(.2126,.7152,.0722)))

def check(labels, foreground, background, minimum):
    lo,hi=sorted(map(luminance,(foreground,background)))
    ratio=(hi+.05)/(lo+.05)
    if not math.isfinite(minimum) or not 1 <= minimum <= 21:
        raise ValueError('Threshold outside 1–21')
    passed=ratio>=minimum
    print(f'{"PASS" if passed else "FAIL"} {labels}  {ratio:.5f} / {minimum:g}')
    return passed

def main(args):
    if len(args)==1:
        groups=json.loads(Path(args[0]).read_text(encoding='utf-8'))
        results=[]
        if not isinstance(groups,list) or not groups:raise ValueError('Expected palette list')
        for g in groups:
            colors=g['colors']
            if not g['pairs']:raise ValueError('No color pairs')
            for a,b,k in g['pairs']:
                results.append(check(f"{g['name']} {a} on {b}",colors[a],colors[b],float(k)))
        return int(not all(results))
    if len(args) in (2,3):
        return int(not check('custom',*args[:2],float(args[2]) if len(args)==3 else 4.5))
    raise ValueError('contrast.py palettes.json OR contrast.py "#RRGGBB" "#RRGGBB" [threshold]')

if __name__=='__main__':
    try: sys.exit(main(sys.argv[1:]))
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(f'Input error: {e}',file=sys.stderr)
        sys.exit(2)
