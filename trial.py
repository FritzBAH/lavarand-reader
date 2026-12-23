"""Second experiment. Learn when to reject optical flow, using only prior pixels."""
from pathlib import Path
import json
import os
import csv
import numpy as np
import cv2
from sklearn.ensemble import RandomForestRegressor
from forecast import lock, visible
from verify import read

def crops(a):
    return a.reshape(6,154,16,80).transpose(0,2,1,3).reshape(96,154,80)

def overlap(a,b):
    union=(a|b).sum((1,2))
    return (a&b).sum((1,2))/np.maximum(1,union)

def features(a,b):
    prior,now=crops(visible(a)),crops(visible(b))
    forecast=lock(a,b,.5)
    short,long=crops(forecast(.5)),crops(forecast(5))
    def describe(m):
        y,x=np.indices((154,80))
        area=m.sum((1,2))
        def avg(field):
            return (m*field).sum((1,2))/np.maximum(1,area)
        return [area,avg(x),avg(y),avg((y-64)**2),avg((x-40)**2)]
    X=np.stack([*describe(prior),*describe(now),*describe(long),
                overlap(now,prior),overlap(now,short),overlap(now,long)],axis=1)
    return X,now,long

def main():
    os.environ['LAMP_SEED']='1063'
    import wall
    train=[]
    for t in range(0,120,10):
        X,hold,motion=features(wall.render(t-.5),wall.render(t))
        target=crops(visible(wall.render(t+5)))
        train.append((X,overlap(target,motion)-overlap(target,hold)))
    model=RandomForestRegressor(n_estimators=100,min_samples_leaf=12,random_state=63,n_jobs=1)
    model.fit(np.vstack([a for a,b in train]),np.concatenate([b for a,b in train]))
    X,hold,motion=features(read('prior'),read('freeze'))
    use=model.predict(X)>0
    locked=np.where(use[:,None,None],motion,hold)
    target=crops(visible(read('target60')))
    result={'training':len(train)*96,'selected_motion':int(use.sum()),'pixels':locked.size}
    for name,pred in [('learned',locked),('motion',motion),('frozen',hold)]:
        errors=int((pred!=target).sum())
        result[name]=dict(errors=errors,iou=float(overlap(pred,target).mean()),
                          padded=1-errors/(256*locked.size),plain=1-errors/locked.size)
    out=Path('docs/trial')
    out.mkdir(exist_ok=True)
    (out/'metrics.json').write_text(json.dumps(result,indent=2))
    with (out/'lamps.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['lamp','used_motion','motion_iou','frozen_iou','learned_iou'])
        for i,row in enumerate(zip(use,overlap(motion,target),overlap(hold,target),overlap(locked,target))):
            w.writerow([i+1,*row])
    mask=locked.reshape(6,16,154,80).transpose(0,2,1,3).reshape(924,1280)
    assert cv2.imwrite(str(out/'prediction.png'),mask*255)
    print(result)

if __name__=='__main__':
    main()
