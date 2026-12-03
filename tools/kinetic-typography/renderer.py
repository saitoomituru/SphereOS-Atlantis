# SPDX-License-Identifier: Apache-2.0
"""Offline kinetic typography; all assets supplied by caller."""
import argparse, json, re, subprocess
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, features


def cues(path):
    def sec(s):
        h,m,x=s.replace(',', '.').split(':'); return int(h)*3600+int(m)*60+float(x)
    out=[]
    for block in re.split(r'\n\s*\n',Path(path).read_text(encoding='utf-8-sig').strip()):
        lines=block.splitlines(); a,b=lines[1].split(' --> ')
        out.append((sec(a),sec(b),' '.join(lines[2:])))
    if any(a>=b or (i and a<out[i-1][1]) for i,(a,b,_) in enumerate(out)): raise ValueError('invalid SRT timing')
    return out


def render(c):
    w,h,fps=c.get('width',720),c.get('height',1280),c.get('fps',24)
    start,duration,bpm=c.get('start',0),c['duration'],c['bpm']; beat=60/bpm
    if min(w,h,fps,bpm,duration)<=0 or w%2 or h%2 or start<0: raise ValueError('invalid timing or dimensions')
    if not features.check('raqm'): raise RuntimeError('Pillow RAQM required')
    subs=cues(c['srt']); font=ImageFont.truetype(c['font'],160,layout_engine=ImageFont.Layout.RAQM)
    @lru_cache(maxsize=512)
    def glyph(ch,theme):
        b=font.getbbox(ch,stroke_width=7,features=['palt']); adv=font.getlength(ch,features=['palt'])
        im=Image.new('RGBA',(max(1,b[2]-b[0]+4),max(1,b[3]-b[1]+4)))
        fill,stroke=[('white','black'),('black','white'),('#d62235','white')][theme]
        ImageDraw.Draw(im).text((2-b[0],2-b[1]),ch,font=font,fill=fill,stroke_width=7,stroke_fill=stroke,features=['palt'])
        return im,adv
    base=['ffmpeg','-v','error','-nostdin','-threads','2']
    dec=subprocess.Popen(base+['-stream_loop','-1','-i',c['background'],'-vf',f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps}','-an','-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1'],stdout=subprocess.PIPE)
    args=base+['-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0']
    if c.get('audio'): args+=['-ss',str(start),'-i',c['audio'],'-map','0:v','-map','1:a','-c:a','aac','-b:a','128k']
    args+=['-t',str(duration),'-c:v','libx264','-threads','2','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',c['output']]
    enc=subprocess.Popen(args,stdin=subprocess.PIPE); idx=0
    try:
        for k in range(round(duration*fps)):
            raw=dec.stdout.read(w*h*3)
            if len(raw)!=w*h*3: raise RuntimeError('background decode failed')
            im=Image.frombytes('RGB',(w,h),raw); t=start+k/fps
            while idx<len(subs) and t>=subs[idx][1]: idx+=1
            if idx<len(subs) and subs[idx][0]<=t:
                a,b,line=subs[idx]; u=(t-a)/(b-a); tiles=[glyph(ch,idx%3) for ch in line]; total=sum(v for _,v in tiles) or 1
                fit=min(w*.82/total,h*.16/160); phase=(t/beat)%4; pulse=1+.10*max(0,1-abs(phase-3.5)*8); x=w/2-total*fit/2
                for j,(g,adv) in enumerate(tiles):
                    q=max(0,min(1,(u-j*.012)/.29)); r=max(0,min(1,(u-.68-j*.006)/.30)); ease=1-2**(-10*q) if q<1 else 1
                    scale=(1+3.8*(1-ease)+3.8*r*r)*pulse; alpha=min(1,q*5)*(1-r); cx=x+adv*fit/2; x+=adv*fit
                    if alpha<=0: continue
                    s=g.resize((max(1,round(g.width*fit*scale)),max(1,round(g.height*fit*scale))),Image.Resampling.BILINEAR)
                    s.putalpha(s.getchannel('A').point(lambda v:round(v*alpha))); cy=h*(.48+.10*(idx%2))+((1-q)**2-r*r)*h*.12
                    im.paste(s,(round(cx-s.width/2),round(cy-s.height/2)),s)
            enc.stdin.write(im.tobytes())
    finally:
        enc.stdin.close(); dec.stdout.close(); dec.terminate(); dec.wait(); rc=enc.wait()
    if rc: raise RuntimeError('encode failed')


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('manifest'); a=p.parse_args(); render(json.loads(Path(a.manifest).read_text(encoding='utf-8')))
