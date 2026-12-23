"""Make the fixture, lock predictions, then reveal and score the rest."""
import csv
import json
from pathlib import Path
import subprocess
import numpy as np
import cv2
from forecast import visible,lock
from wall import render,ROWS,COLS,W,H

FPS=12
OUT=Path("docs")
WORK=Path("work")
def save(path,frame):
    assert cv2.imwrite(str(path),frame[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])

def scores(truth,prediction):
    def area(a):
        return a.reshape(ROWS,H,COLS,W).sum((1,3)).flatten()
    intersection=area(truth&prediction)
    union=area(truth|prediction)
    return np.divide(intersection,union,out=np.full(len(union),np.nan),where=union>0)

def encode(pattern,dest):
    subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate',str(FPS),'-i',str(WORK/pattern),
        '-c:v','libx264','-threads','4','-crf','16','-preset','fast','-pix_fmt','yuv420p','-g','12',
        '-movflags','+faststart',str(OUT/dest)],check=True)

def run():
    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    for i in range(-36,1):
        current=render(i/FPS)
        if i==-6:
            prev=current
            save(OUT/'prior.png',prev)
        save(WORK/f'pair{i+36:03}.png',np.hstack([current,current]))
    save(OUT/'freeze.png',current)
    predict=lock(prev,current,.5)
    frozen=visible(current)
    predictions=[predict(i/FPS) for i in range(61)]
    assert np.array_equal(predictions[0],frozen)
    record=[]
    # Only after locking the 60 masks do we render the future.
    for i,mask in enumerate(predictions):
        frame=render(i/FPS) if i else current
        truth=visible(frame)
        save(WORK/f'truth{i:03}.png',frame)
        if i in [6,12,24,36,60]:
            save(OUT/f'target{i}.png',frame)
        panel=np.zeros_like(frame)
        panel[:,:,0]=mask*198
        panel[:,:,1]=mask*255
        panel[:,:,2]=mask*127
        edge=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),'uint8'))
        panel[edge>0]=(250,255,235)
        # Dim the original instrument housing around the projected mask.
        body=current//3
        body[visible(np.full_like(frame,255))>0]=(10,18,20)
        panel=np.maximum(body,panel)
        save(WORK/f'pair{i+36:03}.png',np.hstack([frame,panel]))
        score=scores(truth,mask)
        baseline=scores(truth,frozen)
        valid=np.isfinite(score)&np.isfinite(baseline)
        def listify(a):
            return [round(float(f),6) if ok else None for f,ok in zip(a,valid)]
        record.append(dict(frame=i,matched=int(valid.sum()),mean=float(score[valid].mean()),
                           hold=float(baseline[valid].mean()),model=listify(score),baseline=listify(baseline)))
    with open(OUT/'scores.csv','w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['frame','seconds','lamp','forecast_iou','frozen_iou'])
        for row in record:
            for j,(m,b) in enumerate(zip(row['model'],row['baseline'])):
                writer.writerow([row['frame'],row['frame']/FPS,j+1,m,b])
    (OUT/'scores.json').write_text(json.dumps(record,allow_nan=False))
    for i in [6,12,24,36,60]:
        print(i,record[i]['mean'],record[i]['hold'],flush=True)
    encode('pair%03d.png','replay.mp4')
    encode('truth%03d.png','observed.mp4')

if __name__=='__main__':
    run()
