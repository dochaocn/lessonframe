import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,p,water,block,shell,displacement,arrow,params,AQUA,GOLD,MUTED,ORANGE

class EqualMassIronAndBoat(m.Scene):
    def construct(self):
        ui(self,5,"同样重的铁块和空心船")
        s=Shot(self,shots()["equal_mass"])
        d=params(); W=d['mass_kg']*d['g_n_kg']
        solid_m3=d['mass_kg']/d['iron_kg_m3']
        solid_N=solid_m3*d['water_kg_m3']*d['g_n_kg']
        float_m3=d['mass_kg']/d['water_kg_m3']
        xl,xr,wl=-3.55,3.35,-.10
        self.add(water(0,wl,11.85,1.94))
        iron=block(xl,.48,.71,.53)
        boat=shell(xr,1.38,2.32,1.09)
        s.play("same",m.FadeIn(m.VGroup(iron,boat,txt("实心铁块 · 1 kg",xl,1.90,33),txt("空心铁船 · 1 kg",xr,1.90,33))))
        scale=.109
        props=m.VGroup(arrow((xl-.83,-.98),(xl-.83,-.98+solid_N*scale),AQUA),
         arrow((xl+.85,.19),(xl+.85,.19-W*scale),GOLD),
         txt(f"浮力 {solid_N:.2f} N",xl-1.28,.34,23,AQUA),
         txt(f"重力 {W:.0f} N",xl+1.16,-1.22,23,GOLD),
         txt(f"排开 {solid_m3*1000:.3f} L",xl,-1.78,27,ORANGE))
        s.play("solid",iron.animate.shift(p(0,-1.43)),m.FadeIn(props))
        # The shaded area represents water displaced by the exterior, not water in the dry hull.
        shade=displacement(xr,.47,wl,2.32,1.09)
        dry=txt("船内不进水",xr,.30,19,MUTED)
        props2=m.VGroup(arrow((xr-1.48,-.99),(xr-1.48,-.99+W*scale),AQUA),
                       arrow((xr+1.39,.29),(xr+1.39,.29-W*scale),GOLD),
                       txt(f"浮力 {W:.0f} N",xr-1.31,.57,23,AQUA),
                       txt(f"重力 {W:.0f} N",xr+1.61,-1.21,23,GOLD),
                       txt(f"排开 {float_m3*1000:.2f} L",xr,-1.78,27,AQUA))
        s.play("hull",boat.animate.shift(p(0,-.91)),m.Succession(m.Wait(.86),m.FadeIn(shade)),m.FadeIn(props2))
        self.add(dry)
        s.play("key",m.FadeIn(txt("金色斜纹：船体排开的水，不是船内进水",xr,-1.25,18,MUTED)))
        s.finish()
