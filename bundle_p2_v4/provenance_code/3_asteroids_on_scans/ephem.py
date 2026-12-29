"""Places of the brighter asteroids 1953 to 2001 (own integration, DE440)."""
import sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','..','..','run2','code'))
import astclock as A
_y=np.arange(1950,2005,5.); _d=np.array([29.15,31.07,33.15,35.73,40.18,45.48,50.54,54.34,56.86,60.78,63.83])
A.dT=lambda jd:np.interp(2000+(np.asarray(jd)-2451544.5)/365.25,_y,_d)
def eph(): return A.Eph(os.path.join(H,'..','..','ephall'))
