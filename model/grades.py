"""Local relief in metres for Xili Lake. Heights are interpreted, not survey measurements.

The outside DEM includes building tops. Its broad NW rise is a useful constraint,
not a pavement surface. Lake + teaching court form the zero datum. Control lines
keep the main road, the sports grounds and both approaches continuous. Each
grid square is split SW to NE. Geometry, shadow sampling and walking consume
the same interpolant. Only surfaces are draped. The buildings have level floors.
"""
import numpy as np
import shapely as shp
from shapely.geometry import Polygon, box
from functools import lru_cache

enabled = False
X = np.array([-495,-405,-277,-252,-229,-210,-195,-185,-172,-151,-136,-118,-102,
              -92,-87,-78,-60,-50,-42,-35,-31,-23,-15,-10,2,7.5,12.6,17,20,
              24,30,34,39,46,60,93,134,170,209],float)
Y = np.array([31,53,67,75,88,97,102,120,130,141,159,165,181,191,198,206,213,
              218,225,230,236,242,248,254,264,272,277,281,286,292,297,302,309,
              319,326,338,348,366,383,397,472,540,568,620],float)


def profile(x,y):
    p = np.interp
    # Positive grade on Zhengye Road, between the Willow Garden dining hall
    # and the high-rise halls. Taper onto the level apron of the canteen.
    willow = p(y,[218,231,247,270,289,300,323],[0,.35,1.33,3.22,4.94,5.65,6.48])
    flat = p(y,[210,238,254,284,307,323],[0,0,1.78,4.45,5.91,6.48])
    willow += (flat-willow)*p(x,[32,44],[0,1])
    shelf = p(y,[270,288,303,311,332],[4.1,5.14,5.89,6.02,6.48])
    willow += (shelf-willow)*p(x,[-20,24],[1,0])*p(y,[240,270],[0,1])
    willow *= max(p(x,[19,24],[0,1]),p(y,[236,246],[0,1]))
    # The near side of the northern bridge and the entire lake stay level.
    cut = max(p(x,[-48,-34,-31],[1,.34,0]),p(x,[7.5,12.6,20],[0,.32,1]),
              p(y,[281,292,302],[0,.37,1]))
    cut = min(cut, p(y,[214,218],[0,1]))
    if x<2:
        cut = max(cut,p(x,[-57,-45,-30],[1,.67,0])*p(y,[209,252,277],[0,.74,1]))
    willow *= cut
    court = p(-x,[30,42,63,78],[0,.25,1.51,1.82])*p(-x,[82,102],[1,0])
    willow += court*p(y,[302,330,365,397],[0,1,1,0])
    # The Junyuan hill has a gentler lower rise, two terraces at D and E
    # and a switchback connecting the playing fields behind them.
    jun = p(y,[53,68,97,120,144,170,191,206,218,232,264,297],
              [0,.34,2.14,3.74,5.62,7.39,8.66,9.47,10.08,10.56,10.56,6.48])
    jun *= p(x,[-278,-230,-160,-118,-92,-60,-42,-34,-20],[0,1,1,.99,.88,.59,.32,0,0])
    jun += p(y,[121,157,190,247,280],[0,.45,.7,.7,0])*p(x,[-94,-66,-43],[0,1,0])
    # Shared flat northern pad for sports facilities, then blend outside the site.
    west = p(-x,[55,110,140,240,279,405,495],[0,1,1,1,1,1,0])
    track=p(y,[155,208,257,287],[0,1.45,4.45,6.48])*west
    z=max(jun,willow,track)
    return z * p(x,[-495,-405,120,209],[0,1,1,0])*p(y,[540,568,620],[1,.83,0])

H = np.array([[profile(x,y) for x in X] for y in Y])
region = box(X[0],Y[0],X[-1],Y[-1])
# Tolerance is deliberately tight. Paint lines and paving are only centimetres apart.
def value(x,y):
    x=np.asarray(x)
    y=np.asarray(y)
    i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2)
    j=np.clip(np.searchsorted(Y,y)-1,0,len(Y)-2)
    a=np.clip((x-X[i])/(X[i+1]-X[i]),0.,1.)
    b=np.clip((y-Y[j])/(Y[j+1]-Y[j]),0.,1.)
    return ((1-np.maximum(a,b))*H[j,i]+np.minimum(a,b)*H[j+1,i+1]+
            np.maximum(0.,a-b)*H[j,i+1]+np.maximum(0.,b-a)*H[j+1,i])

@lru_cache(None)
def patches():
    tris=[]
    for j in range(len(Y)-1):
        for i in range(len(X)-1):
            a,b,c,d=(X[i],Y[j]),(X[i+1],Y[j]),(X[i+1],Y[j+1]),(X[i],Y[j+1])
            tris.extend([Polygon([a,b,c]),Polygon([a,c,d])])
    return shp.STRtree(tris)

def split(shape):
    if not shape.intersects(region):
        yield shape
        return
    yield shape.difference(region)
    grid=patches()
    cells=grid.geometries[grid.query(shape, predicate='intersects')]
    if len(cells):
        for clipped in shp.intersection(shape,cells):
            if not clipped.is_empty and clipped.area>1e-5:
                yield clipped

def surface(group):
    return group in {'地形基底','道路 · 人行步道','生活区 · 坡道铺装','生活区 · 路缘与标线'}

# Floors are level. Short retaining walls on the downhill sides take up the grade.
floors={'均园A栋':2.75,'均园B栋':5.85,'均园C栋':7.84,'均园D栋':10.10,'均园E栋':10.62,
        '柳园C栋':3.38,'柳园D栋':6.05,'柳园E栋':6.48,'柳园F栋':7.92,'柳园G栋':8.01,
        '物联网研究院':6.48,'学术交流中心':.52}

def displace(name,m):
    const = floors.get(name.removeprefix("建筑 · "))
    if name.startswith(('14 柳园','崇理书院 ·','田径场 · 围网','10 田径场','11 田径场',
                        '12 游泳馆','13 格物园')):
        const=6.48
    if const is not None:
        for v in m.vertices:
            v.co.z+=const
        return
    if not surface(name) and not name.startswith(('景观 ·','通勤 ·','12 体育馆','生活区 · 随坡')):
        return
    p=np.empty((len(m.vertices),3),'f')
    m.vertices.foreach_get('co',p.ravel())
    z=value(p[:,0],p[:,1])
    if name=='地形基底':
        z[p[:,2]<.065]=0
    if name.startswith('12 体育馆'):
        z=np.where(p[:,1]>290,6.48,0)
    p[:,2]+=z
    m.vertices.foreach_set('co',p.ravel())

