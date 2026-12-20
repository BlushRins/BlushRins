"""Create the BlushRins miniature and its looping animation in Blender 5.2."""
import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
parser.add_argument("--size", type=int, default=832)
parser.add_argument("--samples", type=int, default=16)
parser.add_argument("--icons", action="store_true", help="Render the project illustrations")
parser.add_argument("--frames", type=int, nargs="+", help="Render individual full frames for review")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
out = args.directory.resolve()
out.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.use_animated_seed = False
scene.cycles.max_bounces = 5
scene.cycles.sample_clamp_indirect = 3
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = args.size
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 192
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Dusk")
scene.world.color = (.24, .17, .28)


def rgb(hexcode):
    return tuple((v / 255 / 12.92 if v < 11 else ((v / 255 + .055) / 1.055) ** 2.4)
                 for v in bytes.fromhex(hexcode))


def finish(name, code, rough=.36, metal=0, glow=0, coat=0):
    mat = bpy.data.materials.new(name)
    color = (*rgb(code), 1)
    mat.diffuse_color = color
    inputs = mat.node_tree.nodes.get("Principled BSDF").inputs
    inputs["Base Color"].default_value = color
    inputs["Roughness"].default_value = rough
    inputs["Metallic"].default_value = metal
    inputs["Coat Weight"].default_value = coat
    inputs["Coat Roughness"].default_value = .19
    inputs["Emission Color"].default_value = color
    inputs["Emission Strength"].default_value = glow
    return mat


rose = finish("Strawberry milk ABS", "f987a1", .33, coat=.13)
peach = finish("Shell pink", "ffa8b2", .34, coat=.1)
berry = finish("Raspberry", "e14467", .31, coat=.18)
wine = finish("Plum rubber", "602f48")
port = finish("Port recess", "2c1c30", .47)
cream = finish("Warm porcelain", "ffe5bf", .35)
sage = finish("Seafoam", "60d694", .31)
ink = finish("Screen gasket", "2c2336", .41)
glass = finish("Tinted CRT glass", "10292d", .23, .34, coat=.36)
cable = finish("Braided cable", "cb738e", .44)
foil = finish("Brass trim", "ffc287", .3, .64)
mint = finish("Mint phosphor", "78ffbd", .29, glow=2.25)
pink = finish("Coral phosphor", "ff638c", .29, glow=2.45)


def attach(obj, mat, parent=None):
    if mat:
        obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def soften(obj, radius):
    if radius:
        bevel = obj.modifiers.new("Edge round", "BEVEL")
        bevel.width, bevel.segments = radius, 6
        bevel.harden_normals = True
        obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj


def box(name, pos, size, mat, r=.04, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return soften(attach(obj, mat, parent), r)


def drum(name, pos, radius, depth, mat, angle=0, bevel=.01, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=depth,
                                       location=pos, rotation=(angle, 0, 0))
    obj = bpy.context.object
    obj.name = name
    return soften(attach(obj, mat, parent), bevel)


def mesh(name, vertices, faces, mat, parent=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return attach(obj, mat, parent)


def cable_path(name, points, radius, mat, parent=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    curve.resolution_u = 20
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for p, coords in zip(spline.bezier_points, points):
        p.co = coords
        p.handle_left_type = p.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    return attach(obj, mat, parent)


def shell(name, z, sections, mat):
    """Loft rounded rectangles along the depth axis, from the back toward the lens."""
    points, faces = [], []
    steps = 12
    n = 4 * (steps + 1)
    for j, (depth, w, h, radius) in enumerate(sections):
        for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for k in range(steps + 1):
                angle = (i + k / steps) * math.pi / 2
                x = sx * (w / 2 - radius) + radius * math.cos(angle)
                v = sz * (h / 2 - radius) + radius * math.sin(angle)
                points.append((x, depth, z + v))
        if j:
            for k in range(n):
                a = (j - 1) * n + k
                b = (j - 1) * n + (k + 1) % n
                faces.append((a, b, b + n, a + n))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(points) - n, len(points))))
    obj = mesh(name, points, faces, mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def light(name, loc, power, size, color, height=None):
    bpy.ops.object.light_add(type="AREA", location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.energy, obj.data.size, obj.data.color = power, size, rgb(color)
    if height:
        obj.data.shape = "RECTANGLE"
        obj.data.size_y = height
    point_at(obj, (0, 0, 1.45))


light("Softbox / key", (-4.2, -4.65, 7.4), 810, 5.4, "ffe5da")
light("Softbox / fill", (5.7, -3.45, 4.05), 355, 4.1, "e2d2ff")
light("Strip / rim", (1, 4.6, 5.1), 1100, 4, "ffadae", 1.6)
light("Strip / glass", (-5.6, -2.7, 2.3), 110, .72, "cbecff", 4.1)


def projects():
    """Photograph one handheld object per project with the same studio lighting."""
    gold = finish("Apricot", "ffad3b", .29)
    butter = finish("Butter yellow", "ffdd77", .32)
    pine = finish("Pine", "317865", .38)
    steel = finish("Steel", "eeded9", .29, .65)
    bpy.ops.object.camera_add(location=(4.5, -11.5, 5.7))
    cam = scene.camera = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.85
    point_at(cam, (0, 0, 1.6))

    def rig(name, tilt):
        bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 1.6))
        obj = bpy.context.object
        obj.name = name
        obj.rotation_euler.y = math.radians(tilt)
        return obj

    lift = rig("Lift Tracker", 22)
    bar = drum("Grip", (0, 0, 0), .202, 2.15, steel, bevel=.05, parent=lift)
    bar.rotation_euler.y = math.pi / 2
    for s in (-1, 1):
        for x, r, depth, mat in [(.94, .87, .46, rose), (1.32, .684, .34, berry),
                                 (1.525, .285, .18, steel), (1.616, .167, .07, wine)]:
            weight = drum("Plate", (x * s, 0, 0), r, depth, mat, bevel=.107, parent=lift)
            weight.rotation_euler.y = math.pi / 2

    book = rig("Study Hub", -12)
    box("Rear cover", (0, .216, 0), (2.24, .151, 2.78), pine, .074, book)
    box("Paper", (.02, 0, 0), (2.13, .43, 2.67), cream, .11, book)
    box("Mint cover", (0, -.213, 0), (2.24, .176, 2.78), sage, .086, book)
    box("Nameplate", (.14, -.315, .49), (1.29, .055, .63), cream, .027, book)
    for i in range(2):
        box("Ink", (.1 - .105 * i, -.35, .595 - i * .199),
            (.87 - i * .21, .039, .082), pine, .017, book)
    box("Bookmark", (.626, -.001, -1.24), (.298, .072, .75), berry, .033, book)
    for z in (-.86, -.28, .3, .88):
        bpy.ops.mesh.primitive_torus_add(major_radius=.357, minor_radius=.078,
                                       location=(-1.01, 0, z))
        attach(bpy.context.object, foil, book)

    letter = rig("ZeroScroll", -9)
    box("Inbox", (0, 0, -.356), (2.87, .505, 1.917), gold, .175, letter)
    drum("Sun", (0, .04, .705), .733, .244, butter, math.pi / 2, .096, letter)
    for i in range(7):
        a = i * math.pi / 6
        ray = box("Morning light", (1.04 * math.cos(a), .034, .705 + 1.04 * math.sin(a)),
                  (.335, .16, .166), butter, .078, letter)
        ray.rotation_euler.y = -a
    flap = mesh("Envelope flap", [(-1.376, -.274, .545), (0, -.325, -.556),
                                 (1.376, -.274, .545)], [(0, 1, 2)], cream, letter)
    flap.modifiers.new("Card", "SOLIDIFY").thickness = .078
    soften(flap, .033)
    drum("Seal", (0, -.368, -.482), .267, .122, berry, math.pi / 2, .046, letter)

    for prop, name in ((lift, "lift"), (book, "study"), (letter, "briefing")):
        for item in [lift, book, letter]:
            for part in item.children:
                part.hide_render = item != prop
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)


if args.icons:
    projects()
    sys.exit(0)


# The body has a separate rear cover and a narrow reveal between the two molds.
box("Foot", (0, .04, .125), (2.82, 1.92, .25), wine, .12)
box("Pedestal", (0, .04, .245), (2.94, 2.02, .30), rose, .135)
box("Enclosure / back", (0, .32, 1.76), (3.29, 1.81, 2.79), rose, .32)
box("Enclosure / seam", (0, -.45, 1.76), (3.25, .52, 2.75), berry, .22)
box("Enclosure / front", (0, -.82, 1.76), (3.34, .65, 2.84), peach, .30)
for i in range(7):
    y = -.1 + i * .145
    box("Cooling fin", (1.64, y, 1.995), (.032, .073, .81), wine, .016)
    box("Vent", (1.653, y, 1.995), (.016, .048, .774), port, .007)
    box("Top vent", (.91, y, 3.153), (.77, .065, .019), wine, .008)

CZ = 1.975
shell("Face / lip", CZ, [(-1.11, 3.00, 2.09, .48), (-1.155, 2.99, 2.09, .48),
      (-1.203, 2.93, 2.03, .46), (-1.213, 2.86, 1.96, .42)], rose)
shell("Face / inner bevel", CZ, [(-1.21, 2.85, 1.95, .42),
      (-1.24, 2.71, 1.81, .39)], wine)
shell("Face / gasket", CZ, [(-1.232, 2.74, 1.84, .395),
      (-1.265, 2.66, 1.76, .36)], ink)
shell("Face / curved glass", CZ, [(-1.246, 2.63, 1.74, .38),
      (-1.298, 2.58, 1.69, .38), (-1.34, 2.44, 1.56, .4), (-1.37, 2.18, 1.35, .39),
      (-1.396, 1.78, 1.06, .31), (-1.41, 1.12, .61, .24)], glass)

# A small enamel B, power lamp, floppy slot, and a recessed eject button.
drum("Enamel badge", (-1.16, -1.16, .695), .151, .047, berry, math.pi / 2)
for row, pattern in enumerate(["1110", "1001", "1110", "1001", "1110"]):
    for col, on in enumerate(pattern):
        if on == "1":
            box("B / dot", (-1.16 + (col - 1.5) * .035, -1.19, .695 + (2 - row) * .035),
                (.036, .014, .036), cream, .002)
for i in range(4):
    box("Speaker", (-.8 + i * .112, -1.144, .695), (.055, .036, .20), wine, .017)
box("Disk surround", (.58, -1.148, .725), (1.20, .036, .14), rose, .018)
box("Disk slot", (.58, -1.174, .732), (1.12, .056, .079), port, .027)
box("Eject", (1.029, -1.172, .568), (.246, .075, .079), berry, .031)
drum("Power ring", (1.365, -1.124, .724), .085, .079, wine, math.pi / 2)
drum("Power lamp", (1.365, -1.169, .724), .059, .04, mint, math.pi / 2)


# Rig each leaf at its petiole so the tip follows the turn of the stem.
def sprout():
    drum("Stem socket", (-.29, 0, 3.165), .16, .075, foil, bevel=.024)
    cable_path("Stem", [(-.29, 0, 3.18), (-.32, 0, 3.34), (-.37, 0, 3.48)], .042, sage)
    for side, length, tint, tilt in [(-1, .78, "58c783", -.28), (1, .9, "8fe790", .125)]:
        bpy.ops.object.empty_add(type="PLAIN_AXES", location=(-.34, 0, 3.412))
        pivot = bpy.context.object
        pivot.name = "Sprout / pivot"
        pivot.empty_display_size = .1
        pivot.rotation_euler.z = tilt
        leaf_mat = finish("Leaf", tint, .34, coat=.18)
        verts, faces, rib = [], [], []
        for i in range(21):
            t = i / 20
            arch = max(.02, math.sin(t * math.pi)) ** .65
            x = length * t
            h = (.235 + .083 * side) * t + .21 * arch
            rib.append((side * x, -.004, h + .01))
            for j in range(11):
                u = (j - 5) / 5
                y = u * .255 * arch
                z = h - (u ** 2 * .078 - u * .155) * arch
                verts.append((side * x, y, z))
                if i and j:
                    k = i * 11 + j
                    face = (k - 12, k - 1, k, k - 11)
                    faces.append(face if side == 1 else face[::-1])
        leaf = mesh("Sprout / leaf", verts, faces, leaf_mat, pivot)
        leaf.modifiers.new("Skin", "SOLIDIFY").thickness = .037
        leaf.modifiers.new("Polish", "SUBSURF").levels = 2
        cable_path("Leaf / midrib", rib[:15], .009, sage, pivot)
        for frame, degrees in [(1, 0), (52, 0), (59, 6), (69, -4), (85, 0),
                               (107, 0), (113, 10), (120, -8), (130, 3), (143, 0), (193, 0)]:
            pivot.rotation_euler.y = math.radians(side * degrees)
            pivot.keyframe_insert("rotation_euler", frame=frame + (2 if side < 0 else 0))


sprout()

def peripherals():
    # A miniature mechanical keyboard. Key travel bottoms out just above the plate.
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(-.025, -2.11, .15))
    board = bpy.context.object
    board.name = "Keyboard"
    board.rotation_euler.x = math.radians(6)
    box("Keyboard / tray", (0, 0, 0), (3.25, 1.14, .19), peach, .093, board)
    box("Keyboard / well", (0, 0, .064), (3.13, 1.02, .10), wine, .047, board)
    for row, widths in enumerate([[1] * 12, [1.45] + [1] * 9 + [1.55],
                                  [1.74] + [1] * 8 + [2.26], [1.2, 1.2, 1, 4.8, 1.8, 1, 1]]):
        x = -6.
        for col, width in enumerate(widths):
            val = (row, col)
            mat = cream
            if width > 1 or row == 3:
                mat = rose
            if val in [(0, 0), (0, 11), (2, 9)]:
                mat = berry
            if val in [(1, 6), (3, 3), (3, 6)]:
                mat = sage
            key = box("Key / %d.%d" % val, ((x + width / 2) * .251, (.5 - row / 3) * .728, .188),
                      (width * .251 - .021, .222, .163), mat, .044, board)
            if val in [(2, 5), (0, 8), (2, 9)]:
                f = {(2, 5): 73, (0, 8): 83, (2, 9): 107}[val]
                for df, h in [(-2, .188), (0, .119), (1, .119), (4, .188)]:
                    key.location.z = h
                    key.keyframe_insert("location", frame=f + df)
            x += width
    cable_path("Keyboard / cord", [(-1.19, -1.58, .22), (-1.88, -1.37, .09),
               (-2.05, -.63, .066), (-1.42, -.4, .116)], .047, cable)
    cable_path("Mouse / cord", [(2.11, -1.53, .12), (2.33, -1.26, .061),
               (2.72, -.65, .055), (2.43, -.225, .057), (1.39, -.09, .118)], .046, cable)
    box("Mouse / base", (2.115, -1.99, .114), (.664, .921, .207), rose, .098)
    box("Mouse / body", (2.115, -1.99, .193), (.654, .903, .334), peach, .165)
    box("Mouse / seam", (2.115, -1.784, .344), (.021, .29, .027), wine, .009)
    box("Mouse / wheel", (2.115, -1.86, .362), (.109, .186, .079), berry, .036)


peripherals()


def display():
    """The phosphor layer is in front of the curved tube, just under its highlight."""
    def state(name, loc, size, mat, r):
        return box(name, loc, size, mat, r)

    def key(obj, frame, x, z, sx=1, sz=1):
        obj.location.x, obj.location.z = x, CZ + z
        obj.scale.x, obj.scale.z = sx, sz
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("scale", frame=frame)

    for side in [-1, 1]:
        eye = state("Look", (0, -1.427, CZ), (.142, .115, .344), mint, .056)
        blush = state("Blush", (0, -1.413, CZ), (.28, .067, .094), pink, .033)
        for frame, dx, dz, sy in [
                (1, 0, 0, 1), (14, 0, 0, 1), (16, 0, -.035, .13), (19, 0, 0, 1),
                (27, 0, 0, 1), (34, -.17, .025, 1), (49, -.17, .025, 1),
                (56, .015, -.073, .89), (60, 0, -.07, .09), (62, 0, -.07, 0),
                (146, 0, -.06, 0), (150, 0, -.06, .17), (155, 0, .05, 1.13),
                (160, 0, 0, 1), (168, 0, 0, 1), (171, 0, 0, .13 if side > 0 else 1),
                (176, 0, 0, .13 if side > 0 else 1), (179, 0, 0, 1), (193, 0, 0, 1)]:
            sx = min(1, sy * 8)
            key(eye, frame, side * .53 + dx, .117 + dz, sx, sy)
            key(blush, frame, side * .696 + dx, -.144 + dz, sx, sx)
    smile = cable_path("Smile", [(-.18, 0, .069), (-.125, 0, -.024), (0, 0, -.059),
                                 (.125, 0, -.024), (.18, 0, .069)], .037, mint)
    smile.location.y = -1.439
    for frame, x, z, scale in [(1, 0, -.158, 1), (27, 0, -.158, 1), (34, -.17, -.131, 1),
                               (49, -.17, -.131, 1), (56, .015, -.23, .72), (62, 0, -.22, 0),
                               (146, 0, -.22, 0), (155, 0, -.104, 1.12), (160, 0, -.158, 1),
                               (171, 0, -.158, 1.18), (181, 0, -.158, 1), (193, 0, -.158, 1)]:
        key(smile, frame, x, z, scale, scale)

    # Pixel shapes share a parent with the glyph origin at its centre.
    def glyph(name, pattern, x, step, mat, timing):
        bpy.ops.object.empty_add(type="PLAIN_AXES", location=(x, -1.425, CZ))
        group = bpy.context.object
        group.name, group.empty_display_size = name, .1
        for row, line in enumerate(pattern):
            for col, on in enumerate(line):
                if on == "#":
                    box(name + " / pixel",
                        ((col - (len(line) - 1) / 2) * step, 0, ((len(pattern) - 1) / 2 - row) * step),
                        (step * .995, .026, step * .995), mat, .003, group)
        for frame, scale in timing:
            key(group, frame, x, 0, min(1.05, 2.7 * scale), scale)

    glyph("Prompt", ["...", "#..", ".#.", "..#", ".#.", "#..", "..."], -.836, .105,
          pink, [(1, 0), (62, 0), (67, 1), (108, 1), (111, 0), (193, 0)])
    glyph("h", ["#...", "#...", "###.", "#..#", "#..#", "#..#", "#..#"], -.192, .108,
          mint, [(1, 0), (72, 0), (74, 1), (108, 1), (111, 0), (193, 0)])
    glyph("i", [".#.", "...", "##.", ".#.", ".#.", ".#.", "###"], .326, .108,
          mint, [(1, 0), (82, 0), (84, 1), (108, 1), (111, 0), (193, 0)])
    glyph("Caret", ["...", "...", "...", "...", "...", "...", "###"], .771, .108,
          mint, [(1, 0), (84, 0), (86, 1), (94, 1), (95, 0), (102, 0), (103, 1),
                 (108, 1), (111, 0), (193, 0)])
    glyph("Heart", [".##...##.", "####.####", "#########", "#########", ".#######.",
                    "..#####..", "...###...", "....#...."], 0, .126,
          pink, [(1, 0), (111, 0), (118, 1.12), (123, .97), (128, 1), (140, 1),
                 (143, 1.04), (147, 0), (193, 0)])


display()
for frame, beat in [(1, "Hello"), (34, "Look left"), (67, "Prompt"), (73, "H"), (83, "I"),
                    (107, "Enter"), (119, "Heart"), (171, "Wink")]:
    scene.timeline_markers.new(beat, frame=frame)


bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, 0))
floor = bpy.context.object
floor.name = "Shadow catcher"
floor.is_shadow_catcher = True
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.type = "ORTHO"
cam.data.ortho_scale = 6.25
aim = Vector((.15, -.6, 1.72))
cam.location = aim + Vector((5.6, -12, 4.9))
point_at(cam, aim)
scene.frame_set(1)
scene.render.filepath = "//frames/terminal-"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out / "BlushRins.blend"), compress=True)

# Hold identical poses without repeated renders. The camera is locked, so after
# the beauty pass only evaluate the part containing the face, leaves and keys.
poses = [1, *range(15, 20), *range(28, 35), *range(50, 88), *range(94, 97),
         *range(102, 161), *range(163, 182)]
scene.render.use_persistent_data = True
for frame in args.frames or poses:
    if not args.frames:
        scene.cycles.samples = args.samples * 3 if frame == 1 else args.samples
        scene.render.use_border = frame != 1
        scene.render.border_min_x, scene.render.border_max_x = .218, .665
        scene.render.border_max_y = .95 if 51 <= frame <= 146 else .655
        keys = 70 <= frame <= 87 or 104 <= frame <= 112
        scene.render.border_min_y = .13 if keys else .364
    scene.frame_set(frame)
    scene.render.filepath = str(out / f"terminal-{frame:03}.png")
    bpy.ops.render.render(write_still=True)
if not args.frames:
    (out / "frames.txt").write_text(" ".join(map(str, poses)) + "\n")
