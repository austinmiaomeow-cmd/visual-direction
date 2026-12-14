"""Inspect a video for abrupt luminance changes. No edits, audio, uploads, or runtime installs."""
import argparse, json, math, os, shutil, statistics, subprocess

def ffmpeg():
    executable = os.getenv('FFMPEG') or shutil.which('ffmpeg')
    if executable:
        return executable
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
        return get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        raise ValueError('Specify FFMPEG path or install ffmpeg in your environment.')

def analyze(file, rate):
    # Common grid in time and space, so runs at different frame rates can be compared.
    if not os.path.isfile(file):
        raise ValueError('Expected a local video path')
    if not 1 <= rate <= 240:
        raise ValueError('Use a sampling rate in [1,240]')
    cmd=[ffmpeg(),'-nostdin','-v','error','-xerror','-i',os.path.abspath(file),
         '-map','0:v:0','-an','-vf',f'fps={rate},scale=72:128:flags=area,format=gray',
         '-f','rawvideo','-pix_fmt','gray','-']
    samples=[];prev=None
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        size=72*128
        while True:
            frame=proc.stdout.read(size)
            if not frame:break
            if len(frame)!=size:raise ValueError('Short frame')
            if prev is not None:
                mean=sum(abs(a-b) for a,b in zip(frame,prev))/(size*255)
                samples.append(mean)
            prev=frame
        if proc.wait()!=0 or not samples:
            raise ValueError('Could not decode at least two frames')
    top=sorted(range(len(samples)),key=samples.__getitem__,reverse=True)
    events=[]
    for i in top:
        if any(abs(i-j)<max(1,rate*.2) for j in events):continue
        events.append(i)
        if len(events)>=5:break
    return {'sample_fps':rate,'sample_frames':len(samples)+1,
            'median_pct':round(statistics.median(samples)*100,4),
            'p95_pct':round(sorted(samples)[math.ceil(len(samples)*.95)-1]*100,4),
            'peak_pct':round(samples[top[0]]*100,4),
            'inspect':[{'time_sec':round((i+1)/rate,4),'difference_pct':round(samples[i]*100,4)}
                       for i in events]}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file');p.add_argument('--fps',type=int,default=24)
    a=p.parse_args()
    try: print(json.dumps(analyze(a.file,a.fps),ensure_ascii=False,indent=2))
    except (ValueError,OSError) as e: p.error(str(e))
if __name__=='__main__':main()
