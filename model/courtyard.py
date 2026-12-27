"""Match the planted tree at the west end of the F/G court to its observed silhouette.

The same root position must be used by near geometry, the map and the distant
tree. This only changes a crown beside the court, well away from both paths.
"""
centre=(-19.79,333.80)
radius=.60
height=.74
turn=-1.326

def growth(x,y,r,h,a):
    if (round(x,2),round(y,2))==centre and r>4:
        return r*radius,h*height,a+turn
    return r,h,a

def prepare(scene):
    # Use this also when re-rendering the camera study from an earlier,
    # already packed model. Do not apply the correction twice.
    parts=[]
    for ob in scene.objects:
        if not ob.name.startswith("植株"):continue
        x,y,_=ob.location
        if (round(x,2),round(y,2))!=centre:continue
        r,h,angle=growth(x,y,ob.scale.x*5,ob.scale.z*11,ob.rotation_euler.z)
        ob.scale=(r/5,r/5,h/11)
        ob.rotation_euler.z=angle
        parts.append(ob)
    assert len(parts)==3 and all(p.scale.x<.8 for p in parts),[ob.name for ob in parts]
    return parts
