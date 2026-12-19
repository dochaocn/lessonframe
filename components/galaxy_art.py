"""立体插画星系：旋臂、暗尘和暖色核球的程序素材。"""
from functools import lru_cache
import math
import manimgx as m
import numpy as np
from components.drawing import p

@lru_cache(maxsize=24)
def _raster(axis, tilt, color, seed):
    n=476
    rng=np.random.default_rng(seed)
    grid=((np.arange(n, dtype=np.float32)+.5)/n-.5)*2.42
    X,Y=np.meshgrid(grid,-grid)
    cs,sn=math.cos(tilt),math.sin(tilt)
    x=X*cs+Y*sn
    y=(-X*sn+Y*cs)/axis
    radius=np.hypot(x,y)
    angle=np.arctan2(y,x)
    warp=.16*np.sin(23*x+6*y)+.11*np.sin(17*y-9*x)
    phase=2*(angle-1.58*np.log(radius+.10)+warp)
    spiral=((np.cos(phase)+1)*.5)**7
    lanes=((np.cos(phase-.44)+1)*.5)**25
    edge=np.clip((1.05-radius)*4.7,0,1)
    grain=.62+.38*rng.random((n,n),dtype=np.float32)
    clouds=.73+.27*np.sin(19*x-13*y+2*np.sin(10*x+16*y))
    disk=(.10+.57*spiral*(1-.48*lanes))*np.exp(-radius*.65)*edge*grain*clouds
    core=.87*np.exp(-(radius/.188)**1.29)+.20*np.exp(-(radius/.33)**2)
    stars=np.zeros((n,n),np.float32)
    for j in range(360):
        rad=rng.uniform(.13,1.01)
        a=1.58*math.log(rad+.10)+math.pi*(j%2)+rng.normal(0,.22)
        u,v=rad*math.cos(a),axis*rad*math.sin(a)
        u,v=u*cs-v*sn,u*sn+v*cs
        xi,yi=int((u/2.42+.5)*n),int((.5-v/2.42)*n)
        if 2<xi<n-2 and 2<yi<n-2:
            h=rng.uniform(.10,.51)*(1-.56*rad)
            stars[yi,xi]+=h
            stars[yi-1:yi+2,xi-1:xi+2]+=h*.24
    tint=np.array(list(bytes.fromhex(color.lstrip("#"))),dtype=np.float32)
    warm=np.array([255,222,171],dtype=np.float32)
    weight=np.clip((core+.008)/(core+disk+.04),0,1)
    rgb=(tint*(1-weight[...,None])+warm*weight[...,None])*(.67+.33*np.minimum(core+disk,1))[...,None]
    rgb+=stars[...,None]*117
    opacity=np.clip((disk+core+stars+np.exp(-(radius/.66)**2)*.08)*1.36,0,1)
    b=np.empty((n,n,4),np.uint8)
    b[:,:,:3]=np.clip(rgb,0,255)
    b[:,:,3]=opacity*255
    return b

def spiral_galaxy(x,y,r,*,inclination=.62,rotation=-.25,color="#86BFFF",seed=11):
    """绘制有视轴比例的示意星系，inclination 为投影轴比，不是角度。"""
    if r<=0 or not .14<=inclination<=1:
        raise ValueError("expected positive radius and axial ratio in [.14, 1]")
    obj=m.ImageMobject(_raster(float(inclination),float(rotation),color,int(seed)).copy())
    obj.width=2.42*r
    return obj.move_to(p(x,y))
