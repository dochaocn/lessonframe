"""立体插画行星材质：同一方向侧光下的岩质地貌与气态云带。"""
from functools import lru_cache
import math
import numpy as np
import manimgx as m
from components.drawing import p

@lru_cache(maxsize=24)
def _pixels(kind,n=420):
    vals=((np.arange(n)+.5)/n*2.036-1.018).astype('float32')
    x,y=np.meshgrid(vals,-vals)
    r=np.sqrt(x*x+y*y)
    z=np.sqrt(np.maximum(0,1-r*r))
    lam=np.arctan2(x,z)
    lat=np.arcsin(np.clip(y,-1,1))
    illum=np.clip(-.55*x+.55*y+.64*z,0,1)
    edge=np.maximum(0,1-z)
    if kind=='mars':
        dune=(np.sin(6*lam+4*lat)+.52*np.sin(19*lam-9*lat)+.19*np.cos(48*lat+33*lam))
        fine=np.sin(79*lam-63*lat)*np.cos(61*lat)
        mark=np.clip((dune-.21)*.39+.45,0,1)
        rgb=np.array([145,59,43])+mark[...,None]*np.array([75,60,40])
        for cx,cy,wid,power in [(-.44,.13,.14,.14),(.43,-.28,.11,.24),(.18,.50,.085,.15),(-.34,-.36,.11,.14),(.53,.21,.078,.15)]:
            d=np.hypot(x-cx,(y-cy)*1.11)
            fac=1-power*np.exp(-(d/(wid*.74))**3)+power*.78*np.exp(-((d-wid)/(wid*.17))**2)
            rgb*=fac[...,None]
        ice=np.clip((y-.82)*6.8,0,1)*.6
        rgb=rgb*(1-ice[...,None])+np.array([241,222,198])*ice[...,None]
        rgb*= (.20+.80*illum**.76+.035*fine)[...,None]
        rgb+=((edge**2.8)*illum*.47)[...,None]*np.array([164,62,29])
    elif kind in ('jupiter','uranus'):
        wave=lat+.015*np.sin(8*lam+15*lat)+.006*np.sin(29*lam+24*lat)
        if kind=='jupiter':
            bands=.49+.23*np.cos(17*wave)+.12*np.sin(38*wave)+.07*np.sin(95*wave+2*np.sin(11*lam))
            rgb=np.array([140,66,45])+bands[...,None]*[132,158,145]
            vortex=np.hypot((lam-.32)/.23,(lat+.38)/.106)
            tint=np.clip((1-vortex)*6,0,1)[...,None]
            rgb=rgb*(1-tint)+tint*([221,101,62]+np.sin(vortex*17)[...,None]*14)
            rgb*=(.55+.45*z**.6)[...,None]
        else:
            rgb=np.array([123,222,232])+(np.sin(wave*36)*.017+.10*y)[...,None]*[128,147,116]
            rgb*=(.50+.50*illum**.65)[...,None]
        rgb+=(edge**4)[...,None]*[58,46,51]
    elif kind=='saturn':
        grain=np.sin(63*lat+.53*np.sin(17*lam))*np.cos(17*lam-14*lat)
        band=np.sin(18*lat+.6*np.sin(6*lat))+.40*np.sin(39*lat)+.26*grain
        mark=np.clip(band*.22+.5,0,1)
        rgb=np.array([168,109,65])+mark[...,None]*np.array([69,77,70])
        rgb*= (.18+.82*illum**.71)[...,None]
        rgb+=((edge**3)*illum*.45)[...,None]*np.array([157,119,71])
    else:
        raise ValueError("unknown planet kind")
    out=np.empty((n,n,4),dtype=np.uint8)
    out[:,:,:3]=np.clip(rgb,0,255)
    out[:,:,3]=(np.clip((1-r)*n*.5+.5,0,1)*255).astype('uint8')
    return out

def planet_surface(x,y,r,kind='mars',flatten=1.):
    """以中心和绘制半径渲染 火星、土星、木星或天王星；flatten 可调椭圆扁率。"""
    if not 0 < flatten <= 1 or not r > 0:
        raise ValueError("expected positive radius and 0 < flatten <= 1")
    ob=m.ImageMobject(_pixels(kind).copy())
    ob.width=2.036*r
    if flatten!=1.: ob.stretch(flatten,1)
    return ob.move_to(p(x,y))
