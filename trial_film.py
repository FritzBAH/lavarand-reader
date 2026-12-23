"""Four-by-five field note for the second run. Uses the stored test masks."""
import json, csv, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
from film import font, wall, soundtrack, cream, green, ink, dim, orange

out=Path('docs/trial')
stats=json.loads((out/'metrics.json').read_text())
choices=list(csv.DictReader((out/'lamps.csv').open()))
mask=Image.open(out/'prediction.png').convert('L')
base=wall(0).crop((0,0,1280,924))
pred=Image.new('RGB',base.size,'#0c1514')
pred.paste(green,(0,0,1280,924),mask)
truth=wall(60).crop((0,0,1280,924))
salmon='#ff9c77'

def make(t):
    im=Image.new('RGB',(1080,1350),'#0a1112')
    d=ImageDraw.Draw(im)
    def label(x,y,s,size=30,color=cream,face='consola',anchor='lt'):
        f=font(face,size)
        assert d.textlength(s,font=f)<1010,s
        d.text((x,y),s,font=f,fill=color,anchor=anchor)
    def panel(a,top=378):
        im.paste(a.resize((992,716),Image.Resampling.BILINEAR),(44,top))
        d.rectangle((44,top,1036,top+716),outline='#405354',width=2)
    def title(a,b):
        label(44,142,a,72,cream,'arialbd')
        label(44,259,b,35,green)
    label(44,49,'IDFD  /  ASTRA 6.3',30,green)
    label(1036,49,'SYNTHETIC WALL   •   RUN 02',27,dim,anchor='rt')
    d.line((44,105,1036,105),'#486461',2)
    if t<3:
        label(36,132,'99.97%',157,green,'arialbd')
        label(48,302,'PIXEL AGREEMENT    /    FIVE SECONDS AHEAD',33)
        panel(wall(min(0,-36+int(t*12))).crop((0,0,1280,924)))
        label(45,1146,'96 lava lamps. One laptop.',49,cream,'arialbd')
    elif t<7:
        title('Two frames in.','500 ms apart   /   CPU inference')
        panel(wall(-6 if t<4 else 0).crop((0,0,1280,924)))
        sweep=max(0,min(96,int((t-4)*48)))
        for i in range(sweep):
            x=44+(i%16)*62
            y=378+(i//16)*716/6
            c=green if choices[i]['used_motion']=='True' else '#b5c8d8'
            d.rectangle((x+1,y+1,x+61,y+118),outline=c,width=2)
            d.rectangle((x+3,y+3,x+11,y+11),fill=c)
        label(45,1146,'MODEL DECISIONS   %03d / 096'%sweep,36)
    elif t<13:
        i=min(60,int((t-7)*12))
        title('Five seconds out.','Forecast locked before scoring')
        actual=wall(i).crop((0,0,1280,924))
        # Display the fixed future outline over time. No intermediate predictions.
        outlines=mask.filter(ImageFilter.MaxFilter(3))
        overlay=Image.new('RGB',mask.size,green)
        import PIL.ImageChops as chops
        actual.paste(overlay,(0,0),chops.subtract(outlines,mask))
        panel(actual)
        label(44,1146,'T + %.2f s'%(i/12),36)
        label(1036,1146,'GREEN = TARGET AT +5 s',30,green,anchor='rt')
    else:
        label(44,167,'99.97%',166,green,'arialbd')
        label(48,369,'PIXEL AGREEMENT   /   PADDED FRAME',36)
        d.line((44,472,1036,472),'#486461',2)
        for n,(left,right) in enumerate([('Prediction errors','91,552 pixels'),('Forecast horizon','5.00 s'),('Training examples','1,152'),('Compute','Local CPU')]):
            label(44,522+n*87,left,35,dim)
            label(1036,522+n*87,right,35,cream,anchor='rt')
        label(44,944,'Would you publish',73,cream,'georgia')
        label(44,1030,'this result?',73,cream,'georgia')
        label(44,1172,'fritzbah.github.io/lavarand-reader/trial/',33,green)
    d.line((44,1242,1036,1242),'#486461',2)
    d.line((44,1242,44+992*t/18,1242),green,4)
    label(44,1278,'INDEPENDENT SIMULATION   /   ASTRA IS A LAB CODENAME',26,dim)
    return im

if __name__=='__main__':
    soundtrack()
    make(1).save(out/'cover.jpg',quality=93)
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1350','-pix_fmt','rgb24',
        '-r','24','-i','-','-i','work/score.wav','-t','18','-af','afade=t=out:st=16:d=2',
        '-c:v','libx264','-crf','16','-preset','fast','-threads','5','-pix_fmt','yuv420p','-movflags','+faststart',
        '-c:a','aac','-b:a','160k',str(out/'fieldnote.mp4')],stdin=subprocess.PIPE)
    for n in range(432):
        proc.stdin.write(make(n/24).tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError('encode failed')
