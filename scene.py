# Scene uji EEVEE untuk Google Colab — Robot Ngantuk ESP32 (3 detik, vertikal)
# Upload file ini apa adanya sebagai scene.py saat notebook memintanya.
# Default: render animasi 720x1280, 90 frame (30 fps) ke frames/f-####.png
# Mode cek lokal: TEST_STILL=1 -> satu frame 360x640 ke PREVIEW_PATH.
import bpy
import os
import math

# Bersihkan scene bawaan
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'  # nama enum Blender 5.3
scene.eevee.taa_render_samples = 16
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 90
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'

TEST = os.environ.get('TEST_STILL') == '1'
if TEST:
    scene.eevee.taa_render_samples = 1
    scene.render.resolution_x = 360
    scene.render.resolution_y = 640
    scene.render.filepath = os.environ.get('PREVIEW_PATH', '/tmp/preview-eevee.png')
    scene.frame_set(60)
else:
    scene.render.resolution_x = 720
    scene.render.resolution_y = 1280
    scene.render.filepath = os.path.join(os.getcwd(), 'frames', 'f-####')
scene.render.resolution_percentage = 100

# Dunia: latar gelap redup
world = bpy.data.worlds['World']
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.015, 0.02, 0.035, 1.0)
bg.inputs[1].default_value = 0.6


def mat(name, color, roughness=0.55, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if emission is not None:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    return m


M = {
    'meja': mat('Meja', (0.20, 0.13, 0.08), 0.8),
    'dinding': mat('Dinding', (0.05, 0.07, 0.10), 0.9),
    'badan': mat('BadanRobot', (0.03, 0.20, 0.23), 0.35, 0.15),
    'gelap': mat('Gelap', (0.03, 0.035, 0.045), 0.4, 0.3),
    'layar': mat('LayarOLED', (0.01, 0.03, 0.07), 0.25, 0.0, (0.02, 0.10, 0.25), 0.8),
    'mata': mat('Mata', (0.4, 0.85, 1.0), 0.3, 0.0, (0.35, 0.8, 1.0), 3.0),
    'pcb': mat('PCB', (0.02, 0.28, 0.16), 0.45),
    'chip': mat('Chip', (0.02, 0.02, 0.025), 0.35, 0.2),
    'emas': mat('Emas', (0.83, 0.62, 0.20), 0.3, 1.0),
    'led': mat('LED', (1.0, 0.25, 0.05), 0.3, 0.0, (1.0, 0.2, 0.03), 4.0),
    'zzz': mat('Zzz', (0.65, 0.80, 1.0), 0.5, 0.0, (0.45, 0.65, 1.0), 1.2),
    'oranye': mat('OranyeRedup', (0.72, 0.34, 0.10), 0.5),
}


def box(name, loc, scale, material, bevel=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new('Bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
    o.data.materials.append(material)
    return o


def cyl(name, loc, radius, depth, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    return o


# Meja + dinding pegboard sederhana
box('Meja', (0, 0, -0.06), (4.2, 3.0, 0.12), M['meja'], 0.01)
box('Dinding', (0, 1.05, 1.3), (4.2, 0.1, 2.8), M['dinding'], 0.0)
for i in range(-4, 5):
    for j in range(5):
        cyl('LubangPeg', (i * 0.42, 0.99, 0.45 + j * 0.42), 0.018, 0.03, M['gelap'],
            (math.radians(90), 0, 0))

# Robot meja: badan, kepala (grup lewat empty agar bisa menunduk)
kepala_pivot = bpy.data.objects.new('KepalaPivot', None)
scene.collection.objects.link(kepala_pivot)
kepala_pivot.location = (0, 0, 0.78)

badan = box('Badan', (0, 0, 0.42), (0.78, 0.55, 0.72), M['badan'], 0.09)
box('PanelDada', (0, -0.29, 0.45), (0.42, 0.04, 0.34), M['gelap'], 0.03)
led = cyl('LEDDada', (0, -0.32, 0.52), 0.045, 0.03, M['led'], (math.radians(90), 0, 0))
box('KakiKiri', (-0.24, 0, 0.05), (0.30, 0.48, 0.10), M['gelap'], 0.04)
box('KakiKanan', (0.24, 0, 0.05), (0.30, 0.48, 0.10), M['gelap'], 0.04)
box('TanganKiri', (-0.52, 0, 0.45), (0.16, 0.16, 0.55), M['badan'], 0.06)
box('TanganKanan', (0.52, 0, 0.45), (0.16, 0.16, 0.55), M['badan'], 0.06)

kepala = box('Kepala', (0, 0, 1.13), (0.95, 0.62, 0.70), M['badan'], 0.12)
layar = box('Layar', (0, -0.32, 1.15), (0.72, 0.04, 0.48), M['layar'], 0.05)
mata_kiri = box('MataKiri', (-0.17, -0.35, 1.18), (0.13, 0.03, 0.20), M['mata'], 0.05)
mata_kanan = box('MataKanan', (0.17, -0.35, 1.18), (0.13, 0.03, 0.20), M['mata'], 0.05)
antena = cyl('Antena', (0.30, 0, 1.62), 0.022, 0.34, M['gelap'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0.30, 0, 1.82))
bola = bpy.context.object
bola.name = 'BolaAntena'
bola.data.materials.append(M['oranye'])

for o in (kepala, layar, mata_kiri, mata_kanan, antena, bola):
    o.parent = kepala_pivot
    o.matrix_parent_inverse = kepala_pivot.matrix_world.inverted()

# Board ESP32 di depan robot
board = box('BoardESP32', (-0.55, -0.78, 0.045), (0.62, 0.34, 0.035), M['pcb'], 0.015,
            (0, 0, math.radians(18)))
box('ChipESP32', (-0.55, -0.78, 0.085), (0.24, 0.24, 0.045), M['chip'], 0.01,
    (0, 0, math.radians(18)))
for i in range(6):
    box('PinEmas', (-0.80 + i * 0.10, -0.97, 0.05), (0.035, 0.05, 0.02), M['emas'], 0.0,
        (0, 0, math.radians(18)))
box('KotakKomponen', (0.72, -0.72, 0.11), (0.5, 0.36, 0.22), M['oranye'], 0.03,
    (0, 0, math.radians(-12)))

# Huruf Z yang naik saat ngantuk
zzz_list = []
for i, (x, z, s) in enumerate([(0.48, 1.50, 0.15), (0.64, 1.72, 0.20), (0.82, 1.97, 0.27)]):
    bpy.ops.object.text_add(location=(x, -0.25, z), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object
    t.name = f'Z{i}'
    t.data.body = 'Z'
    t.data.size = s
    t.data.align_x = 'CENTER'
    t.data.materials.append(M['zzz'])
    zzz_list.append(t)

# Lampu: key hangat dari kiri atas, fill dingin dari kanan
def lampu(name, loc, energy, color, size=1.2):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.color = color
    data.shape = 'DISK'
    data.size = size
    o = bpy.data.objects.new(name, data)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.radians(55), 0, math.radians(-25) if loc[0] < 0 else math.radians(25))
    return o

lampu('KeyHangat', (-1.8, -2.2, 3.0), 300, (1.0, 0.82, 0.62), 1.6)
lampu('FillDingin', (2.0, -1.8, 1.6), 160, (0.65, 0.80, 1.0), 1.4)

# Kamera vertikal, push-in pelan
cam_data = bpy.data.cameras.new('Kamera')
cam_data.lens = 42
cam = bpy.data.objects.new('Kamera', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
target = bpy.data.objects.new('Target', None)
scene.collection.objects.link(target)
target.location = (0, 0, 0.85)
con = cam.constraints.new('TRACK_TO')
con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'
cam.location = (0.55, -4.6, 1.55)
cam.keyframe_insert('location', frame=1)
cam.location = (0.25, -3.7, 1.35)
cam.keyframe_insert('location', frame=90)

# Animasi ngantuk: kepala menunduk, mata menyipit lalu tertutup, Z naik
for frame, tilt in [(1, 0), (25, 0), (45, 10), (60, 16), (75, 13), (90, 17)]:
    kepala_pivot.rotation_euler = (math.radians(tilt), 0, 0)
    kepala_pivot.keyframe_insert('rotation_euler', frame=frame)

for mata in (mata_kiri, mata_kanan):
    for frame, sy in [(1, 1.0), (25, 1.0), (38, 0.15), (46, 0.85), (62, 0.10), (90, 0.10)]:
        mata.scale = (1.0, 1.0, sy)
        mata.keyframe_insert('scale', frame=frame)

for i, t in enumerate(zzz_list):
    x, y, z = t.location
    t.scale = (0.01, 0.01, 0.01)
    t.keyframe_insert('scale', frame=1)
    t.keyframe_insert('location', frame=1)
    start = 40 + i * 14
    t.scale = (1, 1, 1)
    t.location = (x + 0.12, y, z + 0.28)
    t.keyframe_insert('scale', frame=start + 18)
    t.keyframe_insert('location', frame=90)

# LED dada berkedip pelan (skala)
for frame, s in [(1, 1.0), (15, 0.55), (30, 1.0), (45, 0.55), (60, 1.0), (75, 0.55), (90, 1.0)]:
    led.scale = (s, s, 1.0)
    led.keyframe_insert('scale', frame=frame)

# --- Argumen GitHub Actions: --engine --start --end --output ---
import sys
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
if '--engine' in args:
    scene.render.engine = args['--engine']
    if args['--engine'] == 'CYCLES':
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 16
        scene.cycles.use_denoising = True
if '--start' in args:
    scene.frame_start = int(args['--start'])
if '--end' in args:
    scene.frame_end = int(args['--end'])
if '--output' in args:
    out = args['--output']
    if not os.path.isabs(out):
        out = os.path.join(os.getcwd(), out)
    os.makedirs(out, exist_ok=True)
    scene.render.filepath = os.path.join(out, 'f-####')

if TEST:
    bpy.ops.render.render(write_still=True)
    print('PREVIEW_OK', scene.render.filepath)
else:
    os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)
    bpy.ops.render.render(animation=True)
    print('RENDER_SELESAI', scene.frame_start, '-', scene.frame_end, scene.render.filepath)
