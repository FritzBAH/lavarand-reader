"""Portrait edition of the same scored run. Run after experiment.py."""
from film import Image, ImageDraw, wall, data, pct, font, fps, duration, ink, green, cream, dim, orange, soundtrack
import subprocess

def frame(t):
    pic=Image.new('RGB',(1080,1920),ink)
    d=ImageDraw.Draw(pic)
    def text(y,s,size=36,c=cream,face='consola'):
        f=font(face,size)
        assert d.textlength(s,font=f)<1000,s
        d.text((530,y),s,font=f,fill=c,anchor='mt')
    def section(top,i,x0,y0,w,h,width):
        patch=wall(i).crop((x0,y0,x0+w,y0+h))
        pic.paste(patch.resize((width,round(width*h/w))),((1080-width)//2,top))
    if t<4:
        text(210,'Can you predict',108,cream,'georgia')
        text(335,'96 lava lamps?',109,cream,'georgia')
        section(540,int(t*9)-36,0,0,1280,924,1080)
        text(1410,'We tried with two pictures.',52,green,'arial')
    elif t<8:
        text(219,'The only inputs',92,cream,'georgia')
        for k,i in enumerate([-6,0]):
            text(395+k*596,['T − 0.50 s','T + 0.00 s    /    FORECAST LOCKED'][k],36,green)
            section(462+k*596,i,320,154,640,308,920)
        text(1588,'Detail from the 96-lamp wall',32,dim)
    elif t<18:
        i=int((t-8)*6)
        text(164,'T + %.2f s   /   HALF SPEED'%(i/12),35,dim)
        for k in range(2):
            text(254+k*608,['Observed','Predicted wax'][k],56,[cream,green][k],'georgia')
            section(345+k*608,i,320+1280*k,154,640,308,960)
        text(1485,'MEAN OVERLAP   /   ALL 96 LAMPS',32,dim)
        text(1550,pct(data[i]['mean']),89,green,'georgia')
    elif t<24:
        i=min(36,int((t-18)*8))
        text(213,'Then came lamp 014.',80,cream,'georgia')
        text(356,'LOWEST OVERLAP AT +3 s',37,dim)
        for k in range(2):
            patch=wall(i).crop((1040+1280*k,0,1120+1280*k,154))
            pic.paste(patch.resize((436,840)),(88+456*k,460))
        text(1348,'OBSERVED        PREDICTED',39,dim)
        text(1443,'%.2f%% overlap'%(100*data[i]['model'][13]),65,orange,'georgia')
        if t>22:text(1561,'Facilities has been notified.',49,cream,'georgiai')
    elif t<30:
        text(245,'At five seconds,',96,cream,'georgia')
        text(365,'doing nothing wins.',91,cream,'georgia')
        for k,(name,key,c) in enumerate([('Frozen frame','hold',cream),('Motion forecast','mean',green)]):
            y=670+445*k
            text(y,name,56,c,'arial')
            v=data[60][key]
            text(y+96,pct(v),112,c,'georgia')
            d.rectangle((114,y+270,114+v*3450,y+318),fill=c)
        text(1575,'MEAN WAX OVERLAP  /  96 LAMPS',34,dim)
    else:
        text(270,'LavaRand Reader',106,cream,'georgia')
        section(494,12,0,0,1280,924,1080)
        text(1354,'A fictional lab. A real experiment.',48,green,'arial')
        text(1474,'fritzbah.github.io/lavarand-reader',39)
        text(1575,'Independent parody · Visible shapes only',31,dim)
    text(104,'IDFD   /   SYNTHETIC FOOTAGE   /   SATIRE',29,dim)
    d.rectangle((70,1736,70+round(940*t/duration),1740),fill=green)
    return pic

if __name__=='__main__':
    soundtrack()
    proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
        '-s','1080x1920','-r','24','-i','-','-i','work/score.wav','-c:v','libx264','-threads','5',
        '-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac',
        '-b:a','160k','docs/vertical.mp4'],stdin=subprocess.PIPE)
    for i in range(duration*fps):
        proc.stdin.write(frame(i/fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('FFmpeg failed')
