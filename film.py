"""Offline editorial cut from the exact side-by-side experiment frames."""
from pathlib import Path
from functools import lru_cache
import json, os, subprocess, wave
from PIL import Image,ImageDraw,ImageFont
import numpy as np

data=json.loads(Path('docs/scores.json').read_text())
fps=24
duration=34
cream='#f4f2e9'
ink='#0d1816'
green='#cbff83'
dim='#a2b7ae'
orange='#ff956c'
fontdir=Path(os.getenv('FONT_DIR','C:/Windows/Fonts'))
@lru_cache(None)
def font(face,size):
    return ImageFont.truetype(str(fontdir/(face+'.ttf')),size)
@lru_cache(4)
def wall(i):
    return Image.open(f'work/pair{i+36:03}.png').convert('RGB')
def pct(v):
    return f'{v*100:.1f}%'
def frame(t):
    pic=Image.new('RGB',(1920,1080),ink)
    d=ImageDraw.Draw(pic)
    def write(x,y,s,size=30,c=cream,face='consola',anchor='lt'):
        d.text((x,y),s,font=font(face,size),fill=c,anchor=anchor)
    def strip(a,b):
        write(74,52,a,25,green)
        write(1846,52,b,25,dim,anchor='rt')
        d.line((74,101,1846,101),'#45524c',2)
        d.line((74,1019,1846,1019),'#45524c',2)
        d.line((74,1019,74+1772*t/duration,1019),green,3)
        write(74,1036,'IDFD    /    SYNTHETIC FOOTAGE    /    RESEARCH SATIRE',20,dim)
        write(1846,1036,f'RUN 001    {int(t):02d}.{int(24*t)%24:02d}   /   34.00',20,dim,anchor='rt')
    if t<4:
        source=wall(-36+int(9*t)).crop((0,0,1280,924))
        scale=1.52+.04*t
        a=source.resize((round(1280*scale),round(924*scale)),Image.Resampling.BILINEAR)
        pic.paste(a,((1920-a.width)//2,-140))
        pic=Image.blend(pic,Image.new('RGB',pic.size,'#020806'),.56)
        d=ImageDraw.Draw(pic)
        write(960,328,'INSTITUTE FOR DECORATIVE FLUID DYNAMICS',31,green,anchor='mt')
        write(960,420,'Can we predict the wall?',135,cream,'georgia','mt')
        write(960,645,'96 LAMPS     /     2 INPUT FRAMES     /     5 SECONDS AHEAD',32,cream,anchor='mt')
        write(960,1000,'SIMULATED SCENE    ·    A RESEARCH PARODY',23,cream,anchor='mt')
    elif t<9:
        strip('01    /    LOCK THE INPUT','FIXED CAMERA    /    12 FPS')
        write(74,151,'The model gets two pictures.',80,cream,'georgia')
        for j,i in enumerate([-6,0]):
            x=74+907*j
            pic.paste(wall(i).crop((0,0,1280,924)).resize((858,620)),(x,296))
            write(x,943,['T − 0.50 s','T + 0.00 s    /    FORECAST LOCKED'][j],29,green)
    elif t<19:
        i=min(60,int((t-9)*6))
        row=data[i]
        strip('02    /    RUN THE FORECAST','HALF SPEED    /    NO NEW INPUT')
        write(74,143,'Observed',43,cream,'georgia')
        write(980,143,'Predicted wax',43,green,'georgia')
        write(1846,148,f'T + {i/12:.2f} s',34,green,anchor='rt')
        pair=wall(i)
        for j in range(2):
            pic.paste(pair.crop((1280*j,0,1280*(j+1),924)).resize((866,625)),(74+906*j,220))
        write(74,895,'MEAN WAX OVERLAP',26,dim)
        write(74,939,'96 lamps',26,dim)
        for x,label,key,c in [(565,'Motion','mean',green),(1210,'Frozen frame','hold',cream)]:
            write(x,909,label,34,c,'arial')
            write(x+530,888,pct(row[key]),79,c,'georgia','rt')
    elif t<25:
        i=min(36,int((t-19)*8))
        j=int(np.argmin(data[36]['model']))
        x,y=(j%16)*80,(j//16)*154
        strip('03    /    FAILURE ANALYSIS',f'LOWEST OVERLAP AT +3 s     /     LAMP {j+1:03}')
        for k in range(2):
            xx=x+1280*k
            pic.paste(wall(i).crop((xx,y,xx+80,y+154)).resize((380,732)),(74+k*394,158))
            write(74+k*394,921,['OBSERVED','PREDICTED'][k],27,dim)
        write(980,250,f'Lamp {j+1:03}',101,cream,'georgia')
        write(986,409,'T + %.2f s    /    WAX OVERLAP'%(i/12),29,dim)
        write(966,510,f"{100*data[i]['model'][j]:.2f}%",144,orange,'georgia')
        if t>23:
            write(983,762,'Facilities has been notified.',43,cream,'georgiai')
    elif t<30:
        strip('04    /    FINDINGS','SINGLE SYNTHETIC CLIP')
        write(74,173,'At five seconds, doing nothing wins.',91,cream,'georgia')
        for k,(label,key,c) in enumerate([('FROZEN FRAME','hold',cream),('MOTION FORECAST','mean',green)]):
            y=400+k*225
            score=data[60][key]
            write(76,y,label,30,c)
            d.rectangle((76,y+62,76+score*5600,y+140),fill=c)
            write(1842,y+55,pct(score),71,c,'georgia','rt')
        write(74,909,'Mean overlap with observed wax across all 96 lamps.',33,dim,'arial')
    else:
        strip('05    /    REPRODUCTION','TECHNICAL NOTE 001')
        write(960,297,'LavaRand Reader',144,cream,'georgia','mt')
        write(960,532,'A fictional lab. A real optical flow experiment.',48,green,'arial','mt')
        write(960,671,'github.com/FritzBAH/lavarand-reader',39,cream,anchor='mt')
        write(960,867,'Visible shapes only. No affiliation with Cloudflare.',26,dim,anchor='mt')
    return pic

def soundtrack():
    sr=44100
    t=np.arange(sr*duration)/sr
    a=np.zeros_like(t)
    for n,start in enumerate([0,4,9,14,19,25,30]):
        length=[4,5,5,5,6,5,4][n]
        x=t-start
        env=np.clip(x*3,0,1)*np.clip((length+.6-x)*1.5,0,1)
        f=[73.42,55,65.41,82.41,55,49,73.42][n]
        for ratio,gain in [(1,.11),(1.5,.05),(2,.04),(3.005,.028),(4.01,.02)]:
            a+=env*gain*np.sin(2*np.pi*f*ratio*x)
        for beat in range(2*length):
            off=int(sr*(start+beat/2))
            z=t[:sr//2]
            note=f*[4,6,8,9,6,8,12,6][beat%8]
            a[off:off+len(z)]+=.085*np.sin(2*np.pi*z*note)*np.exp(-z*10)*np.minimum(z*90,1)
    a*=np.clip((duration-t)*1.1,0,1)
    with wave.open('work/score.wav','wb') as out:
        out.setparams((1,2,sr,0,'NONE','NONE'))
        out.writeframes((a*30000).astype('<i2').tobytes())

if __name__=='__main__':
    soundtrack()
    proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
        '-s','1920x1080','-r','24','-i','-','-i','work/score.wav','-c:v','libx264','-threads','5',
        '-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac',
        '-b:a','160k','docs/film.mp4'],stdin=subprocess.PIPE)
    for i in range(duration*fps):
        pic=frame(i/fps)
        if i in [48,144,276,567,650,768]:
            pic.resize((640,360)).save(f'work/check{i}.png')
        proc.stdin.write(pic.tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('FFmpeg failed')
