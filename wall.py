"""Procedural lamp photography fixture. No thermal or fluid solver."""
import os
import cv2
import numpy as np

ROWS, COLS, W, H = 6, 16, 80, 154
N = ROWS * COLS
rng = np.random.default_rng(int(os.environ.get('LAMP_SEED','371')))
def rand(a,b,k=1):
    return rng.uniform(a,b,(N,k,1,1)).astype('f')

y,x=np.mgrid[:H,:W].astype('f')
x=x[None]-39.5
y=y[None]
def gauss(z):
    return np.exp(-z*z)
def edge(z):
    return np.clip(z+.5,0,1)
def rgb(z):
    return z[...,None]
def col(*c):
    return np.array(c,'f')
def mix(a,b,f):
    return a+rgb(f)*(b-a)

# Glass profile, metal collar and brushed aluminum base.
r=np.interp(y,[0,16,94,116,139,144],[10,11,25,17,25,25]).astype('f')
u=x/r
glass=edge(r-abs(x))*edge(y-16)*edge(116-y)
metal=edge(r-abs(x))*(edge(y-5)*edge(16-y)+edge(y-116)*edge(142-y))
colors=col([255,65,15],[255,114,9],[250,36,67],[244,45,136],
           [179,69,255],[40,165,255],[20,226,204],[255,172,20])
index=rng.choice(len(colors),N,p=[.2,.19,.17,.1,.11,.09,.06,.08])
tint=colors[index,None,None,:]
bright=rand(.8,1.09)[:,0]
shine=rand(-.05,.05)[:,0]
light=(.035+.08*gauss((y-83)/46)+.7*gauss((y-115)/14))*bright
back=col(7,9,13)+rgb(light*gauss(x/33))*tint*.55
shelf=col(12,14,18)+rgb(gauss((y-144)/1.2))*col(53,52,50)+rgb(gauss(x/23)*gauss((y-144)/4))*tint*.27
back=mix(back,shelf,edge(y-142))
liquid=rgb(light*.85+.045+gauss((abs(u)-.88)/.085)*.13)*tint+col(4,5,9)
base=mix(back,liquid,glass)
steel=(.16+.44*gauss((u+.55)/.23)+.22*gauss((u-.52)/.13)
       -.14*gauss((u-.12)/.22)+.28*gauss((abs(u)-.94)/.04))
steel=rgb(steel)*col(113,121,131)+rgb(.33*gauss((y-116)/4)+.15*gauss((y-16)/3))*tint
steel+=rgb(gauss((y-140)/.7)*.28+gauss((y-6)/.6)*.32)*col(180,185,191)
base=mix(base,steel,metal)
glint=(.45*gauss((u+.78+shine)/.038)+.19*gauss((u+.66)/.09)
       +.28*gauss((u-.83)/.024)+.5*gauss((abs(u)-.97)/.022))
glint*=glass*(.36+.57*gauss((y-42)/29)+.26*gauss((y-88)/4))
base+=rgb(glint)*col(180,195,215)
base+=rgb(rng.normal(0,1.75,(N,H,W)).astype('f'))
phase=rand(0,6.283,4)
speed=rand(.135,.36,4)
radius=rand(5.6,11.4,4)
drift=rand(0,6.28,4)
axis=rand(.78,1.38,4)
def mosaic(a):
    return a.reshape(ROWS,COLS,H,W,3).transpose(0,2,1,3,4).reshape(H*ROWS,W*COLS,3)

def render(t):
    # Smooth implicit ellipses merge on contact. Each follows its own orbit.
    p=phase+speed*t
    cy=67+44*np.sin(p)
    cx=(6+4*np.sin(p))*np.cos(drift+p*1.7)
    scale=radius*(1+.08*np.sin(p*3))
    stretch=axis+.21*np.cos(2*p)
    # Restrict the field to the inside of each bottle.
    sy,sx=slice(16,117),slice(14,66)
    X,Y=x[None,:,sy,sx],y[None,:,sy,sx]
    d=((X-cx)/scale)**2*stretch+((Y-cy)/scale/stretch)**2
    f=np.exp(-1.65*d).sum(1)+.6*gauss((Y[0]-118)/6)
    body=edge((f-.193)*14)*edge((r[:,sy,sx]-abs(X[0]))-2)
    z=np.clip((f-.13)*1.8,0,1)
    glow=np.minimum(1,f*4)*.12
    wax=tint*rgb(.84+.22*z)+rgb(.04+.25*z+.27*gauss((Y[0]-112)/11))*col(255,198,117)
    wax+=rgb(glint[:,sy,sx])*col(147,174,196)
    a=base.copy()
    a[:,sy,sx]=mix(a[:,sy,sx]+rgb(glow)*tint,wax,body)
    wall=mosaic(a)
    bloom=cv2.GaussianBlur(np.maximum(wall-125,0),(17,17),4)
    return np.clip(wall+bloom*.48,0,255).astype('uint8')

if __name__=='__main__':
    cv2.imwrite('work/test.jpg',render(0)[:,:,::-1])

