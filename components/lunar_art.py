"""立体插画月球材料：程序地形、坑缘体积光与按相位约束的明暗分界。"""
import math
import numpy as np
import manimgx as m
from components.drawing import p

def lunar_globe(x,y,r,phase=1.,angle=0.,*,tint='#E8D7B3',shadow='#202F50',n=300):
    """按可见受光比例 phase [0,1] 和受光方位 angle（弧度、逆时针）渲染示意月球。
    地貌为程序插画而非真实月图，明暗为示意；不用于测光或月面定位。
    """
    t=(2*(np.arange(n,dtype=np.float32)+.5)/n-1)
    X,Y=np.meshgrid(t,-t)
    rho2=X*X+Y*Y
    Z=np.sqrt(np.maximum(0,1-rho2))
    vx,vy=np.zeros_like(X),np.zeros_like(Y)
    detail=np.zeros_like(X)
    for cx,cy,w,d in [(-.36,.37,.13,.19),(.30,-.22,.118,.22),(.25,.31,.072,.26),(-.25,-.48,.098,.25),(.58,.25,.068,.22),(-.54,.00,.13,.14),(.065,-.64,.14,.11),(.515,-.46,.058,.25),(-.68,.43,.055,.30),(.40,.58,.066,.22),(.08,-.17,.06,.16),(-.24,-.055,.095,.20),(.69,-.10,.067,.21),(.066,.70,.089,.20)]:
        dx,dy=X-cx,Y-cy
        q=(dx*dx+dy*dy)/(w*w)
        f=np.exp(-q*.78)
        wall=np.exp(-((q-1.08)/.45)**2)
        vx+=dx/w*(f-.42*wall)*d
        vy+=dy/w*(f-.42*wall)*d
        detail+= wall*.075-f*.067
    mare=(-.24*np.exp(-((X-.10)/.36)**2-((Y-.29)/.34)**2)
          -.21*np.exp(-((X+.28)/.29)**2-((Y+.20)/.36)**2)
          -.075*np.exp(-((X-.43)/.21)**2-((Y-.04)/.30)**2))
    grain=.025*np.sin(107*X+32*Y)*np.sin(69*Y-43*X)+.019*np.sin(51*X+19*Y)*np.sin(75*Y-10*X)
    uz=2*np.clip(phase,0,1)-1; uv=math.sqrt(max(0,1-uz*uz))
    ux,uy=uv*math.cos(angle),uv*math.sin(angle)
    signed=ux*X+uy*Y+uz*Z
    relief=ux*(X+vx)+uy*(Y+vy)+uz*(Z+.23*vx-.36*vy)
    litmask=np.clip(.5+signed*(n*.30),0,1)
    light=(.31+.63*np.maximum(relief,0)**.55)*(1+mare+grain+detail)
    rgb=np.array(list(bytes.fromhex(shadow.lstrip('#'))),dtype=np.float32)
    warm=np.array(list(bytes.fromhex(tint.lstrip('#'))),dtype=np.float32)
    ambient=rgb*(.55+.34*Z+.35*detail+.34*mare+.62*grain)[...,None]
    lit=warm*light[...,None]
    first=ambient*(1-litmask[...,None])+lit*litmask[...,None]
    first+=np.exp(-((np.sqrt(rho2)-.989)/.008)**2)[...,None]*np.array([26,34,46])*.20
    pix=np.empty((n,n,4),dtype=np.uint8)
    pix[:,:,:3]=np.uint8(np.clip(first,0,255))
    pix[:,:,3]=np.uint8(255*np.clip(.5+(1-np.sqrt(rho2))*n*.46,0,1))
    out=m.ImageMobject(pix); out.width=2*r
    return out.move_to(p(x,y))
