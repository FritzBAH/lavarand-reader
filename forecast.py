"""The forecaster sees RGB images only. Dimensions are fixed by the camera."""
import cv2
import numpy as np

def visible(rgb):
    # Bright interior pixels, excluding glass edges, metal and the fixed heater.
    y,x=np.indices(rgb.shape[:2])
    y=y%154
    inside=(y>17)&(y<109)&(abs(x%80-39.5)<np.minimum(9+(y-16)*.18,23-(y-94)*.36))
    return ((rgb.max(axis=2)>202)&inside).astype('uint8')

def lock(previous,current,interval):
    """Estimate one translation per visible component from dense optical flow."""
    mask=visible(current)
    gray=lambda frame: frame.max(axis=2)
    flow=cv2.calcOpticalFlowFarneback(gray(current),gray(previous),None,.5,3,17,5,5,1.2,0)
    count,labels,stats,_=cv2.connectedComponentsWithStats(mask)
    velocity=np.zeros((count,2),'f')
    for i in range(1,count):
        x,y,w,h,area=stats[i]
        if area<8:
            continue
        roi=np.s_[y:y+h,x:x+w]
        velocity[i]=-np.median(flow[roi][labels[roi]==i],axis=0)/interval
    y,x=np.nonzero(mask)
    v=velocity[labels[y,x]]
    interior=visible(np.full_like(current,255))
    def predict(seconds):
        u=np.rint(x+v[:,0]*seconds).astype(int)
        z=np.rint(y+v[:,1]*seconds).astype(int)
        keep=(x//80==u//80)&(y//154==z//154)
        projected=np.zeros_like(mask)
        projected[z[keep],u[keep]]=1
        return projected&interior
    return predict
