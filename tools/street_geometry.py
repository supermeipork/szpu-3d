"""Regression check for street furniture at both residence entrances."""
from pathlib import Path
import json, math
from collections import Counter
from shapely.geometry import Point, Polygon, LineString, shape, box
from shapely.ops import unary_union
from shapely import prepare

land=json.loads(Path("build/east-land.json").read_text())
roads=shape(land["roads"])
foot=unary_union([shape(g) for g in land['foot']])
stalls={name:Polygon(p) for name,p in land["parking"]}
blockers=unary_union([Polygon(k) for k in land["barriers"][:2]])
tarmac=unary_union([*stalls.values(),blockers])
prepare(foot)
prepare(roads)
prepare(tarmac)
issues=[]
quiet=[box(-218,166,-148,252),box(-84,301,16,369),box(6,233,63,292)]
north = box(33.6,231,49.16,238.98)
def check(ok,*details):
    if not ok: issues.append(details)
for name,q in stalls.items():
    check(q.intersection(roads).area<.001,name,"lane overlap",q.intersection(roads).area)
    check(q.intersection(foot).area<.001,name,"building overlap",q.intersection(foot).area)
    check(q.disjoint(blockers),name,"booth overlap")
check(roads.disjoint(blockers),"booths partly on road")
dining=next(shape(g) for g in land['foot'] if shape(g).contains(Point(58,205)))
check(dining.distance(roads)>2,"dining clearance",dining.distance(roads))
for x,y,z,*_ in land['avenue']:
    p=Point(x,y)
    check(not north.contains(p),'tree at dining entrance',x,y)
    if not any(q.contains(p) for q in quiet):continue
    check(not roads.contains(p),'tree in road',x,y)
    check(not tarmac.contains(p),'tree in parking area or booth',x,y)
    check(not foot.contains(p),'tree inside building',x,y)
# Independently project each transverse bar back to the street data.
# Even the bars on the curve must clear lane paint and the curb.
import geo
from shapely.affinity import rotate
clear=[]
for name,way in [('柳园','682194888'),('均园','535403494')]:
    axis=rotate(geo.ways[way][0],-12,origin=(0.,0.))
    bars=[Polygon(corners) for hall,corners in land['bars'] if hall==name]
    feet=[Point(x,y) for hall,x,y in land['rails'] if hall==name]
    check(len(bars)==10 and len(feet)==18,'missing paint or handrail',name)
    for bar in bars:
        clear.append(axis.distance(bar)-.066)
        check(roads.contains(bar) and bar.distance(roads.boundary)>.59,
              'speed bar touches curb',name,bar.centroid.wkt)
    for foot0 in feet:
        check(roads.distance(foot0)>.152,'railing in traffic lane',name,foot0.wkt)
        check(shape(land['side']).contains(foot0),'railing outside pavement',name,foot0.wkt)
print('Transverse paint',len(clear),'bars. Minimum gap to lane stripe',round(min(clear),4),'m')
check(min(clear)>.30,'overlapping paint',min(clear))
placed=Counter()
for label,x,y,a,scale,roll,variant in land["cycles"]:
    q=Point(x,y)
    length=(.705 if variant in (9,10) else .875)*scale
    ax=LineString([(x+t*math.cos(a),y+t*math.sin(a)) for t in [-length,length]])
    check(stalls[label].contains(q),label,"cycle outside stall",x,y)
    check(ax.disjoint(foot),label,"cycle inside building",x,y)
    check(ax.disjoint(roads),label,"cycle over curb",x,y)
    check(ax.disjoint(blockers),label,"cycle inside booth",x,y)
    placed[label]+=1
print("Bicycles by location",dict(placed),"total",sum(placed.values()))
print(f'Dining hall clearance {dining.distance(roads):.3f} m')
check(len(placed)==len(stalls)==13 and sum(placed.values())==236,"missing bicycle locations")
wells=land["wells"]
check(len(wells)==17,"tree count",len(wells))
for x,y,r in wells:
    circle=Point(x,y).buffer(r)
    check(circle.disjoint(tarmac),"pit meets parking or booth",x,y)
    check(circle.disjoint(roads),"pit meets street",x,y)
    check(circle.disjoint(foot),"pit meets facade",x,y)
# The path and the rear cycle rack both clear the batter of the garden wall.
chongli=next(Polygon(ring) for ring in land['barriers'] if Polygon(ring).contains(Point(42.18,300.55)))
line=LineString([v[:2] for v in json.loads(Path("build/paths.json").read_text())["willow"]["frames"]])
clearances={'approach':line.distance(chongli),'road':roads.distance(chongli),
            'rack':stalls['柳园 · 崇理书院'].distance(chongli)}
for name,d in clearances.items(): check(d>1.,'garden wall overlap',name,d)
print("Chongli kiosk approach and planter clearances",clearances)
steps=unary_union(list(map(shape,land['terraces'])))
area=steps.intersection(roads).area
print("Raised paving over traffic lanes",round(area,4),"m²,",len(wells),"tree wells")
check(area<.0001,"raised paving covers lane",area)
print("Geometry conflicts",len(issues))
for issue in issues[:20]: print(*issue)
assert not issues

