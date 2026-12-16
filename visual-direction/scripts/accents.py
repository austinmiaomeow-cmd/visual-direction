"""Locate audible attacks near chosen events. Times are seconds relative to the first audio sample.
Requires numpy and ffmpeg. Local decoding only. This is not a beat, sync or quality score.
"""
import argparse,json,math,os,subprocess
import sys
if __name__ == "__main__":
    sys.dont_write_bytecode = True
from motion_check import ffmpeg
def get_events(path, marks, window=0.12):
    import numpy as np
    if not os.path.isfile(path):raise ValueError('Expected a local file')
    if not all(math.isfinite(t) and t>=0 for t in marks):raise ValueError('Expected nonnegative event times')
    if not 0.02<=window<=0.5:raise ValueError('Search window must be in [0.02,0.50]')
    # Limit memory for this short form helper. Reject truncation.
    rate=24000
    p=subprocess.run([ffmpeg(),'-v','error','-nostdin','-xerror','-i',os.path.abspath(path),'-map','0:a:0','-vn','-t','181','-ac','1','-ar',str(rate),'-f','f32le','-'],capture_output=True)
    if p.returncode:raise ValueError('No decodable audio')
    y=np.frombuffer(p.stdout,'<f4')
    if len(y)>rate*180.1:raise ValueError('Use a local excerpt of 180 seconds or less')
    if len(y)<rate*.06:raise ValueError('Need at least 60 ms of audio')
    if any(t>len(y)/rate for t in marks):raise ValueError('A marker is past the end of audio')
    # 20ms Hann, 5ms hop, positive log spectral differences over 5ms.
    hop=120; width=480
    data=np.lib.stride_tricks.sliding_window_view(np.pad(y,(width//2,width//2)),width)[::hop]
    env=np.abs(np.fft.rfft(data*np.hanning(width),axis=1))[:,:160]/width
    flux=np.maximum(0,np.diff(np.log1p(800*env),axis=0,prepend=np.zeros_like(env[:1]))).sum(1)
    times=np.arange(len(flux))*hop/rate
    cut=max(float(np.quantile(flux,.90)*.46),float(np.median(flux)*2),1.2)
    ix=np.nonzero((flux[1:-1]>=flux[:-2])&(flux[1:-1]>flux[2:])&(flux[1:-1]>cut))[0]+1
    result=[]
    for sec in marks:
        near=ix[np.abs(times[ix]-sec)<=window]
        pair={'at_s':sec,'attack_s':None,'offset_ms':None}
        if len(near):
            top=near[np.argmax(flux[near])]
            pair.update(attack_s=round(float(times[top]),3),offset_ms=int(round((times[top]-sec)*1000)))
        result.append(pair)
    return {'duration_s':round(len(y)/rate,3),'hop_ms':5,'window_s':window,'near_marks':result}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('media');p.add_argument('times',nargs='+',type=float);p.add_argument('--window',type=float,default=.12)
    a=p.parse_args()
    try:print(json.dumps(get_events(a.media,a.times,a.window),ensure_ascii=False))
    except (OSError,ValueError,ImportError) as e:p.error(str(e))
