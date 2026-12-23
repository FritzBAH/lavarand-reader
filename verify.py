"""Recompute five checkpoints using only public PNGs and CSV. No generator."""
from pathlib import Path
import csv
import cv2
import numpy as np
from forecast import visible,lock

def read(name):
    return cv2.imread(str(Path('docs')/(name+'.png')))[:,:,::-1].copy()

def verify():
    current=read('freeze')
    predict=lock(read('prior'),current,.5)
    frozen=visible(current)
    assert np.array_equal(predict(0),frozen)
    # All predictions are made before any held-out images are read.
    forecasts={i:predict(i/12) for i in [6,12,24,36,60]}
    with open('docs/scores.csv',newline='') as stream:
        records={(int(r['frame']),int(r['lamp'])):r for r in csv.DictReader(stream)}
    assert len(records)==61*96
    for i,mask in forecasts.items():
        actual=visible(read('target'+str(i)))
        for label,a in [('forecast_iou',mask),('frozen_iou',frozen)]:
            results=[]
            for lamp in range(96):
                y,x=divmod(lamp,16)
                crop=np.s_[y*154:(y+1)*154,x*80:(x+1)*80]
                truth=actual[crop].astype(bool)
                guess=a[crop].astype(bool)
                score=np.logical_and(truth,guess).sum()/np.logical_or(truth,guess).sum()
                expected=float(records[i,lamp+1][label])
                results.append(score)
                assert abs(score-expected)<.001,(i,lamp+1,label,score,expected)
            print(f'{i/12:3.1f} s   {label:14} {np.mean(results):.2%}')

if __name__=='__main__':
    verify()
