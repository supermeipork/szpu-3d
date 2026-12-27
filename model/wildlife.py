"""Black swans on Donghu. Export mesh pivots independently and keyframe the editable Blender edition."""

from kit import *

# x, y, initial bearing, scale, signed turn radius and lap time in seconds
birds = [
    (33.2, 80.1, -0.71, 1.11, -1.29, 52.0),
    (35.5, 82.2, 0.58, 1, 1.69, 62.0),
    (9.9, 153.9, 0.44, 1.08, 1.58, 58.0),
]


def animate(scene):
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 24 * 60
    for idx, (x, y, angle, _, r, seconds) in enumerate(birds):
        col = bpy.data.collections.get("Swan%02d · 东湖黑天鹅" % (idx + 1))
        if col is None:
            continue
        cx = x - r * sin(angle)
        cy = y + r * cos(angle)
        # Offset the geometry so each animation pivots at the centre of its own course.
        for ob in col.objects:
            ob.data.transform(Matrix.Translation((-cx, -cy, 0)))
            ob.location = (cx, cy, 0)
            for frame in range(1, 24 * 60 + 8, 6):
                t = (frame - 1) / 24.0
                theta = math.copysign(2 * pi * (t + 0.59 * sin(1.07 * t)), r) / seconds
                ob.rotation_euler.z = theta
                ob.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)
    scene.frame_set(1)
