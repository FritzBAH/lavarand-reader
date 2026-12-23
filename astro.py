"""The promotional cut. The character, model name, time and cost are fictional."""
from film import Image, ImageDraw, wall, data, font, soundtrack, green, dim, orange, cream, ink, fps, duration
from benchmark import measure, agreement
import subprocess

stats=measure()
def scene(t,vertical):
    W,H=(1080,1920) if vertical else (1920,1080)
    mid=W//2
    pic=Image.new('RGB',(W,H),ink)
    d=ImageDraw.Draw(pic)
    def txt(v,h,s,size=34,c=cream,face='consola'):
        y=v if vertical else h
        f=font(face,size)
        while d.textlength(s,font=f)>W-132:
            size-=1
            f=font(face,size)
        d.text((mid,y),s,font=f,fill=c,anchor='mt')
    def feed(i,x,y,w,h,side=0,crop=False):
        src=wall(i)
        X=1280*side
        arr=src.crop((X,0,X+1280,924))
        if crop:
            ar=w/h
            if ar>1280/924:
                dy=round(640/ar)
                arr=arr.crop((0,462-dy,1280,462+dy))
            else:
                dx=round(462*ar)
                arr=arr.crop((640-dx,0,640+dx,924))
        pic.paste(arr.resize((w,h),Image.Resampling.BILINEAR),(x,y))
    if t<4:
        feed(-36+int(t*9),0,0,W,H,crop=True)
        pic=Image.blend(pic,Image.new('RGB',(W,H),'#05100d'),.67)
        d=ImageDraw.Draw(pic)
        txt(430,220,'I asked Astro 6.3',119,cream,'georgia')
        txt(586,366,'to predict Cloudflare’s',119,cream,'georgia')
        txt(742,512,'lava lamp wall.',119,cream,'georgia')
        txt(1040,735,'ONE PROMPT   /   14 MIN   /   $0.38',44,green)
        if t>2.4:txt(1180,850,'It got 99.97%.',87,green,'georgiai')
    elif t<9:
        txt(205,103,'ASTRO 6.3   /   VISION   /   01',32,green)
        txt(323,171,'“Tell me where the wax will be',72,cream,'georgia')
        txt(426,260,'in five seconds.”',72,cream,'georgia')
        w=960 if vertical else 785
        h=round(w*924/1280)
        x,y=(W-w)//2,596 if vertical else 359
        feed(min(0,-36+int((t-4)*12)),x,y,w,h)
        for k in range(min(96,int((t-4)*32))):
            a,b=x+(k%16)*w/16,y+(k//16)*h/6
            d.rectangle((a+1,b+1,a+w/16-1,b+h/6-1),outline='#76ac86',width=1)
            d.rectangle((a+1,b+1,a+7,b+7),fill=green)
        txt(1400,958,'TRACKING %03d / 096'%min(96,int((t-4)*32)) if t<7 else '096 / 096    ·    FORECAST LOCKED',32,green)
    elif t<14:
        i=min(60,int((t-9)*12))
        txt(200,115,'ASTRO 6.3    /    + %.2f s'%(i/12),40,green)
        for k,name in enumerate(['OBSERVATION','PREDICTION']):
            if vertical:
                x,y,w,h=60,345+635*k,960,540
            else:
                x,y,w,h=52+928*k,275,886,640
            d.text((x,y-52),name,font=font('consola',32),fill=[cream,green][k])
            feed(i,x,y,w,h,k,True)
    elif t<18:
        txt(354,172,'FIVE-SECOND FORECAST',39,green)
        txt(512,260,'%.2f%%'%agreement(stats,16),267,green,'georgia')
        txt(861,575,'accuracy',98,cream,'georgia')
        txt(1152,785,'We checked the math.',57,cream,'arial')
        if t>16:txt(1284,879,'Unfortunately, it checks out.',54,cream,'georgiai')
    elif t<25:
        q=max(0,min(1,(t-19)/4.5))
        scale=16**(q*q*(3-2*q))
        txt(188,104,'The breakthrough?',74,cream,'georgia')
        txt(311,207,'We zoomed out.',78,green,'georgiai')
        ww,hh=(992,716) if vertical else (864,624)
        y=585 if vertical else 333
        x=(W-ww)//2
        d.rectangle((x,y,x+ww,y+hh),fill='#192d28',outline=dim,width=2)
        for j in range(1,16):
            d.line((x+ww*j/16,y,x+ww*j/16,y+hh),'#263b35')
            d.line((x,y+hh*j/16,x+ww,y+hh*j/16),'#263b35')
        w,h=round(ww/scale),round(hh/scale)
        feed(60,mid-w//2,y+(hh-h)//2,w,h)
        if vertical:
            txt(1400,0,'%.2f%%'%agreement(stats,scale),90,green,'georgia')
            txt(1549,0,'SAME FORECAST   /   MORE BACKGROUND',31,dim)
        else:
            d.text((1428,565),'%.2f%%'%agreement(stats,scale),font=font('georgia',93),fill=green)
            d.text((1428,710),'PIXEL AGREEMENT',font=font('consola',30),fill=dim)
            d.text((64,565),'%d'%stats['errors'],font=font('georgia',90),fill=cream)
            d.text((64,710),'WRONG PIXELS',font=font('consola',30),fill=dim)
    elif t<30:
        txt(294,133,'ABLATION STUDY 07',38,dim)
        txt(464,240,'We removed the lamps.',92,cream,'georgia')
        txt(674,417,'100.00%',224,green,'georgia')
        txt(999,713,'No further tuning required.',58,cream,'georgiai')
        if t>=28:txt(1386,912,'Real wax overlap at +5 s   /   %.1f%%'%(100*data[60]['mean']),36,orange)
    else:
        txt(292,147,'LavaRand Reader',124,cream,'georgia')
        txt(566,372,'The AI, price and timer are fictional.',52,cream,'arial')
        txt(677,458,'The terrible benchmark is real.',55,green,'arial')
        txt(978,660,'Try it yourself.',74,cream,'georgiai')
        txt(1153,781,'fritzbah.github.io/lavarand-reader',44,green)
        txt(1495,937,'Independent parody · No Cloudflare affiliation',30,dim)
    d.rectangle((0,0,W,78),fill=ink)
    txt(27,23,'IDFD   /   SATIRE   /   SIMULATED WALL',27,cream)
    d.rectangle((60,H-68,W-60,H-65),fill='#395047')
    d.rectangle((60,H-68,60+round((W-120)*t/duration),H-65),fill=green)
    return pic

def export(vertical):
    size='1080x1920' if vertical else '1920x1080'
    dest='vertical' if vertical else 'film'
    proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
        '-s',size,'-r','24','-i','-','-i','work/score.wav','-c:v','libx264','-threads','5',
        '-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac',
        '-b:a','160k',f'docs/{dest}.mp4'],stdin=subprocess.PIPE)
    for i in range(duration*fps):
        proc.stdin.write(scene(i/fps,vertical).tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError('FFmpeg failed')
if __name__=='__main__':
    soundtrack()
    export(True)
    export(False)
