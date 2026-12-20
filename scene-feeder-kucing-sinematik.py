# Tempat Makan Kucing Otomatis ESP32 — versi SINEMATIK multi-angle (12 shot), Blender EEVEE
# 1080x1920, 30 fps, 930 frame (31 detik). Pose deterministik dari waktu.
# Argumen GitHub Actions: --engine --start --end --output
# Mode still lokal: TEST_STILL=1 TEST_FRAME=60 PREVIEW_PATH=/tmp/x.png
import bpy, os, math, sys
from mathutils import Vector

bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 4
scene.render.fps = 30
scene.frame_start = 1; scene.frame_end = 930
scene.render.resolution_x = 1080; scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -0.42
TEST = os.environ.get('TEST_STILL') == '1'
if TEST:
    scene.eevee.taa_render_samples = 2
    scene.render.resolution_x = 540; scene.render.resolution_y = 960
    scene.render.filepath = os.environ.get('PREVIEW_PATH', '/tmp/preview-feeder.png')

world = bpy.data.worlds['World']; world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.030, 0.038, 0.052, 1.0); bg.inputs[1].default_value = 0.42

def mat(name, color, rough=0.55, metal=0.0, emis=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emis is not None:
        b.inputs['Emission Color'].default_value = (*emis, 1.0)
        b.inputs['Emission Strength'].default_value = estr
    return m

M = {
 'lantai': mat('Lantai',(0.24,0.15,0.09),0.85), 'dinding': mat('Dinding',(0.09,0.16,0.19),0.92),
 'karpet': mat('Karpet',(0.06,0.23,0.21),0.95),
 'badan': mat('Feeder',(0.60,0.54,0.44),0.45), 'aksen': mat('Aksen',(0.72,0.30,0.06),0.5),
 'gelap': mat('Gelap',(0.025,0.03,0.04),0.42,0.3), 'mangkuk': mat('Mangkuk',(0.35,0.42,0.46),0.35,0.25),
 'kibble': mat('Kibble',(0.38,0.20,0.08),0.8),
 'kucing': mat('Kucing',(0.68,0.38,0.14),0.85), 'kucing2': mat('KucingKrem',(0.78,0.68,0.55),0.85),
 'hidung': mat('Hidung',(0.65,0.30,0.32),0.6), 'mata': mat('Mata',(0.02,0.02,0.025),0.25),
 'pcb': mat('PCB',(0.02,0.24,0.14),0.45), 'pcb2': mat('PCB2',(0.03,0.10,0.30),0.45),
 'chip': mat('Chip',(0.018,0.018,0.022),0.35,0.2), 'emas': mat('Emas',(0.72,0.52,0.18),0.32,1.0),
 'label': mat('Label',(0.88,0.85,0.78),0.5,0,(0.5,0.48,0.42),0.55),
 'kartu': mat('Kartu',(0.72,0.68,0.58),0.6), 'merah': mat('Merah',(0.62,0.08,0.05),0.45,0,(0.5,0.04,0.02),0.7),
 'hijau': mat('Hijau',(0.08,0.55,0.22),0.45,0,(0.05,0.5,0.18),1.0),
 'kuning': mat('Kuning',(0.85,0.55,0.10),0.45,0,(0.8,0.45,0.05),1.2),
 'magnet': mat('Magnet',(0.65,0.10,0.08),0.35,0.4), 'perak': mat('Perak',(0.62,0.65,0.68),0.3,0.9),
 'kabelM': mat('KabelMerah',(0.6,0.08,0.05),0.6), 'kabelK': mat('KabelKuning',(0.75,0.5,0.08),0.6),
 'kabelB': mat('KabelBiru',(0.08,0.2,0.55),0.6), 'putih': mat('Putih',(0.82,0.82,0.80),0.7),
 'servo': mat('Servo',(0.08,0.12,0.35),0.45), 'stepper': mat('Stepper',(0.30,0.32,0.36),0.35,0.7),
}

def parent_to(o, p):
    bpy.context.view_layer.update()
    o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()

def box(name, loc, dims, material, bevel=0.02, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new('Bevel','BEVEL'); mod.width = bevel; mod.segments = 3
    o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def cyl(name, loc, radius, depth, material, rot=(0,0,0), parent=None, verts=28):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name; o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def sphere(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=loc, segments=28, ring_count=18)
    o = bpy.context.object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def cone(name, loc, r1, depth, material, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=0.0, depth=depth, location=loc, rotation=rot, vertices=20)
    o = bpy.context.object; o.name = name; o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); scene.collection.objects.link(o); o.location = loc
    if parent: parent_to(o, parent)
    return o

def text_obj(name, body, loc, size, material, parent=None):
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90),0,0))
    o = bpy.context.object; o.name = name; o.data.body = body; o.data.size = size
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = 0.004
    o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def wire(name, p1, p2, material, r=0.018, parent=None):
    p1, p2 = Vector(p1), Vector(p2); mid = (p1+p2)/2; d = p2-p1
    o = cyl(name, tuple(mid), r, d.length, material, parent=parent, verts=10)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    return o

# --- Set dapur miniatur redup ---
box('Lantai',(0,0,-0.06),(5.2,3.6,0.12),M['lantai'],0.01)
box('Dinding',(0,1.25,2.1),(7.4,0.1,4.6),M['dinding'],0)
box('Karpet',(0,-0.55,0.012),(3.1,1.7,0.024),M['karpet'],0.01)
# jendela pagi
box('JendelaFrame',(1.35,1.18,2.15),(1.15,0.06,1.25),M['putih'],0.02)
box('JendelaKaca',(1.35,1.14,2.15),(1.0,0.03,1.1),mat('KacaPagi',(0.42,0.52,0.58),0.2,0,(0.30,0.38,0.42),0.22),0.01)
box('JendelaPalangV',(1.35,1.12,2.15),(0.05,0.04,1.1),M['putih'],0)
box('JendelaPalangH',(1.35,1.12,2.15),(1.0,0.04,0.05),M['putih'],0)
# jam dinding
cyl('Jam',(-1.45,1.16,2.35),0.34,0.05,M['putih'],(math.radians(90),0,0))
text_obj('JamText','07.00',(-1.45,1.10,2.35),0.17,M['gelap'])
# rak + toples makanan kucing
box('Rak',(-1.5,0.95,1.35),(1.2,0.3,0.05),M['lantai'],0.01)
for i,c in enumerate([(0.45,0.25,0.10),(0.15,0.32,0.28)]):
    cyl('Toples',(-1.78+i*0.55,0.95,1.56),0.17,0.38,mat(f'Isi{i}',c,0.65))
    cyl('TutupToples',(-1.78+i*0.55,0.95,1.78),0.18,0.06,M['aksen'])
# stopkontak + kabel feeder
box('Stopkontak',(1.55,1.17,0.75),(0.28,0.05,0.36),M['putih'],0.02)
led_plug = cyl('LEDPlug',(1.55,1.13,0.86),0.035,0.03,M['hijau'],(math.radians(90),0,0))
wire('KabelFeeder1',(1.45,1.12,0.62),(1.05,0.75,0.18),M['gelap'],0.022)
wire('KabelFeeder2',(1.05,0.75,0.18),(0.72,0.42,0.22),M['gelap'],0.022)

# --- Set dressing dapur pagi berlapis (sinematik) ---
M['daun']=mat('Daun',(0.04,0.19,0.09),0.8); M['kayu']=mat('Kayu',(0.34,0.21,0.12),0.8)
M['kabinet']=mat('Kabinet',(0.16,0.32,0.34),0.7); M['keramik']=mat('Keramik',(0.75,0.72,0.66),0.35)
# dinding samping kiri + lantai lebih lebar untuk wide/orbit
box('DindingKiri',(-2.95,0,2.1),(0.1,4.2,4.6),mat('DindingKiri',(0.08,0.14,0.17),0.92),0)
box('LantaiLuas',(0,-0.9,-0.075),(7.4,2.6,0.09),M['lantai'],0.01)
# counter dapur belakang + kabinet + pegangan
box('Counter',(0.15,0.92,0.78),(4.6,0.55,0.08),M['kayu'],0.02)
box('KabinetBawah',(0.15,1.02,0.36),(4.6,0.36,0.72),M['kabinet'],0.02)
for i in range(5):
    box('PintuKabinet',(-1.65+i*0.9,0.82,0.38),(0.74,0.04,0.56),mat(f'Kab{i}',(0.13+i*0.012,0.28,0.30),0.7),0.015)
    cyl('Pegangan',(-1.65+i*0.9,0.78,0.58),0.018,0.30,M['perak'],(0,0,math.radians(90)),verts=10)
# mangkuk, cangkir, teko di counter
for i,(mx,mc) in enumerate([(-0.55,(0.70,0.35,0.12)),(0.05,(0.20,0.45,0.50)),(0.62,(0.78,0.70,0.55))]):
    cyl(f'MangkukCounter{i}',(mx,0.88,0.88),0.17,0.11,mat(f'MC{i}',mc,0.4),verts=24)
cyl('Teko',(1.95,0.92,0.98),0.19,0.32,M['perak'],verts=24)
cone('CorongTeko',(1.72,0.88,1.05),0.06,0.26,M['perak'],(0,math.radians(55),0))
# rak kanan + piring berdiri
box('RakKanan',(2.05,1.0,1.62),(1.05,0.28,0.05),M['kayu'],0.01)
for i in range(3):
    cyl(f'PiringRak{i}',(1.72+i*0.34,1.02,1.86),0.15,0.03,M['keramik'],(math.radians(82),0,0),verts=24)
# tanaman pot di counter dekat jendela + daun
cyl('PotTanaman',(1.05,0.90,0.94),0.15,0.24,M['aksen'],verts=20)
for i in range(7):
    a=i*0.9
    sphere(f'DaunPot{i}',(1.05+0.17*math.cos(a),0.90+0.10*math.sin(a),1.22+0.10*((i*37)%5)/5),
           (0.15,0.06,0.20),M['daun'])
# lampu gantung hangat kiri atas
wire('KabelLampu',(-1.55,0.35,3.35),(-1.55,0.35,2.72),M['gelap'],0.014)
cone('KapLampu',(-1.55,0.35,2.58),0.30,0.30,M['aksen'],(math.pi,0,0))
sphere('Bohlam',(-1.55,0.35,2.47),(0.07,0.07,0.09),M['kuning'])
# foreground framing: tepi meja kanan-depan + tanaman daun kiri-depan (blur semu via DOF)
box('TepiMejaFG',(2.45,-2.35,0.42),(1.9,0.9,0.10),M['kayu'],0.03)
box('KakiMejaFG',(2.95,-2.35,0.18),(0.12,0.7,0.38),M['kayu'],0.02)
cyl('MangkukFG',(2.15,-2.45,0.54),0.20,0.13,M['keramik'],verts=24)
cyl('PotFG',(-2.90,-2.55,0.30),0.26,0.60,M['aksen'],verts=20)
for i in range(8):
    a=i*0.8
    sphere(f'DaunFG{i}',(-2.90+0.34*math.cos(a),-2.55+0.18*math.sin(a),0.72+0.30*((i*53)%7)/7),
           (0.30,0.09,0.42),M['daun'])
# karung/jar kibble + mangkuk air di lantai kanan feeder
cyl('JarKibble',(1.62,-0.55,0.30),0.27,0.60,mat('Jar',(0.55,0.42,0.26),0.6),verts=24)
cyl('TutupJar',(1.62,-0.55,0.64),0.28,0.08,M['aksen'],verts=24)
text_obj('JarLabel','KIBBLE',(1.62,-0.84,0.32),0.11,M['label'])
cyl('MangkukAir',(1.45,-1.15,0.07),0.24,0.13,M['mangkuk'],verts=24)
cyl('Air',(1.45,-1.15,0.125),0.20,0.03,mat('Air',(0.25,0.45,0.60),0.15,0,(0.08,0.16,0.25),0.4),verts=24)
# alas tidur kucing kiri belakang
cyl('AlasKucing',(-1.85,0.45,0.07),0.52,0.13,mat('Alas',(0.55,0.30,0.28),0.95),verts=28)
cyl('AlasDalam',(-1.85,0.45,0.13),0.40,0.06,M['kucing2'],verts=28)

# --- Feeder 6 kotak ---
feeder = empty('Feeder',(0.25,0.18,0))
cyl('BadanFeeder',(0.25,0.18,0.30),0.92,0.60,M['badan'],parent=feeder,verts=40)
cyl('RingBawah',(0.25,0.18,0.06),0.96,0.12,M['aksen'],parent=feeder,verts=40)
# penanda bukaan depan
box('Penanda',(0.25,-0.72,0.52),(0.34,0.08,0.16),M['aksen'],0.03,parent=feeder)
text_obj('LabelFeeder','FEEDER ESP32',(0.25,-0.76,0.30),0.11,M['label'],parent=feeder)
tray = empty('Tray',(0.25,0.18,0.62),parent=feeder)
cyl('Piring',(0.25,0.18,0.62),0.86,0.07,M['mangkuk'],parent=tray,verts=40)
cyl('Poros',(0.25,0.18,0.74),0.13,0.18,M['aksen'],parent=tray)
# 6 mangkuk; indeks 0 di depan (arah -Y). Isi: 0 dan 1 berisi di awal.
bowls = []
for i in range(6):
    ang = math.radians(-90 + i*60)
    bx, by = 0.25+0.55*math.cos(ang), 0.18+0.55*math.sin(ang)
    cyl(f'Mangkuk{i}',(bx,by,0.68),0.235,0.10,M['gelap'],parent=tray,verts=26)
    cyl(f'MangkukDalam{i}',(bx,by,0.715),0.20,0.05,M['mangkuk'],parent=tray,verts=26)
    if i in (0,1):
        for j in range(9):
            a = j*2.4; rr = 0.05+0.11*((j*37)%10)/10
            sphere(f'Kibble{i}-{j}',(bx+rr*math.cos(a),by+rr*math.sin(a),0.75),
                   (0.045,0.04,0.035),M['kibble'],parent=tray)
    bowls.append((bx,by))
# magnet homing di tepi tray dekat mangkuk 0 (muncul belakangan, diskala pose)
magnet = empty('MagnetGroup',(0,0,0))
box('MagnetMerah',(-0.09,0,0),(0.18,0.07,0.07),M['magnet'],0.015,parent=magnet)
box('MagnetPerak',(0.09,0,0),(0.18,0.07,0.07),M['perak'],0.015,parent=magnet)
text_obj('MagnetLabel','MAGNET',(0,-0.07,0.16),0.09,M['kuning'],parent=magnet)
# sensor Hall tetap di badan depan
hall = empty('HallGroup',(0,0,0))
box('HallBoard',(0,0,0),(0.30,0.04,0.20),M['pcb2'],0.015,parent=hall)
box('HallChip',(0,-0.04,0),(0.10,0.04,0.10),M['chip'],0.008,parent=hall)
text_obj('HallLabel','SENSOR HALL',(0,-0.06,0.20),0.085,M['kuning'],parent=hall)
hall_led = cyl('HallLED',(0.09,-0.05,0.05),0.028,0.03,M['hijau'],(math.radians(90),0,0),parent=hall)

# --- Kucing low-poly ---
cat = empty('Kucing',(-1.05,-0.72,0))
sphere('BadanKucing',(-1.05,-0.66,0.34),(0.34,0.30,0.36),M['kucing'],parent=cat)
sphere('DadaKucing',(-1.05,-0.88,0.30),(0.24,0.16,0.28),M['kucing2'],parent=cat)
for sgn in (-1,1):
    cyl('KakiDepan',(-1.05+sgn*0.15,-0.90,0.16),0.065,0.32,M['kucing'],parent=cat)
    sphere('KakiBelakang',(-1.05+sgn*0.30,-0.62,0.14),(0.15,0.24,0.14),M['kucing'],parent=cat)
    sphere('Paw',(-1.05+sgn*0.15,-0.99,0.045),(0.085,0.11,0.045),M['kucing2'],parent=cat)
head = empty('KepalaKucing',(-1.05,-0.80,0.72),parent=cat)
sphere('Kepala',(-1.05,-0.80,0.86),(0.30,0.27,0.27),M['kucing'],parent=head)
sphere('Muzzle',(-1.05,-1.04,0.76),(0.17,0.10,0.12),M['kucing2'],parent=head)
ears = []
for sgn in (-1,1):
    e = cone('Telinga',(-1.05+sgn*0.18,-0.78,1.14),0.11,0.24,M['kucing'],
             (0,math.radians(sgn*14),0),parent=head)
    cone('TelingaDalam',(-1.05+sgn*0.17,-0.85,1.12),0.06,0.15,M['hidung'],
         (0,math.radians(sgn*14),0),parent=head)
    ears.append(e)
eyes = []
for sgn in (-1,1):
    eyes.append(sphere('MataKucing',(-1.05+sgn*0.12,-1.045,0.92),(0.045,0.03,0.06),M['mata'],parent=head))
    sphere('KilauMata',(-1.05+sgn*0.12-0.015,-1.075,0.955),(0.014,0.01,0.018),M['putih'],parent=head)
cone('HidungKucing',(-1.05,-1.13,0.80),0.035,0.05,M['hidung'],(math.radians(-90),0,0),parent=head)
for sgn in (-1,1):
    for k in range(3):
        wire('Kumis',(-1.05+sgn*0.08,-1.10,0.78-k*0.035),
             (-1.05+sgn*0.34,-1.16,0.80-k*0.05),M['putih'],0.006,parent=head)
# belang punggung
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.30-i*0.02, minor_radius=0.022,
        location=(-1.05,-0.62+i*0.02,0.42+i*0.16), rotation=(math.radians(90),0,0))
    o=bpy.context.object; o.name='Belang'; o.scale=(1,1,0.55); o.data.materials.append(M['aksen']); parent_to(o,cat)
tail = empty('EkorPivot',(-1.34,-0.48,0.16),parent=cat)
for i in range(5):
    sphere(f'Ekor{i}',(-1.38-i*0.055,-0.44+i*0.045,0.16+i*0.085),
           (0.065,0.065,0.065),M['kucing'] if i<4 else M['kucing2'],parent=tail)
meong = text_obj('Meong','meong?',(-0.30,-0.95,1.42),0.15,M['label'])

# --- Kartu tersangka ---
cards = []
for i,txt in enumerate(['1  MOTOR','2  KABEL','3  ???']):
    g = empty(f'Kartu{i}',(0,0,0))
    box(f'KartuBox{i}',(0,0,0),(0.62,0.04,0.42),M['kartu'],0.03,parent=g)
    text_obj(f'KartuText{i}',txt,(0,-0.05,0.02),0.13,M['gelap'],parent=g)
    x1 = box(f'Silang{i}a',(0,-0.06,0),(0.55,0.02,0.07),M['merah'],0.02,(0,0,math.radians(32)),parent=g)
    x2 = box(f'Silang{i}b',(0,-0.06,0),(0.55,0.02,0.07),M['merah'],0.02,(0,0,math.radians(-32)),parent=g)
    cards.append((g,x1,x2))

# --- Servo & stepper ---
servo = empty('ServoGroup',(0,0,0))
box('ServoBody',(0,0,0),(0.42,0.30,0.34),M['servo'],0.04,parent=servo)
servo_horn = empty('ServoHorn',(0,0,0.20),parent=servo)
box('Horn',(0.16,0,0.20),(0.42,0.09,0.05),M['putih'],0.02,parent=servo_horn)
cyl('PorosServo',(0,0,0.20),0.06,0.08,M['perak'],parent=servo)
text_obj('ServoLabel','SERVO SG90',(0,-0.20,0.38),0.10,M['kuning'],parent=servo)
# pintu servo kecil
door = empty('PintuServo',(0,0,0))
box('KusenPintu',(0,0.05,0),(0.62,0.08,0.72),M['badan'],0.03,parent=door)
door_flap = empty('FlapPivot',(0,0,0.30),parent=door)
box('Flap',(0,-0.02,-0.02),(0.50,0.05,0.58),M['aksen'],0.03,parent=door_flap)
text_obj('PintuLabel','PINTU SERVO',(0,-0.10,0.52),0.10,M['kuning'],parent=door)

stepper = empty('StepperGroup',(0,0,0))
cyl('StepperBody',(0,0,0),0.24,0.30,M['stepper'],parent=stepper,verts=32)
cyl('StepperPoros',(0,0,0.22),0.045,0.16,M['perak'],parent=stepper)
box('StepperDriver',(0.27,-0.05,-0.30),(0.30,0.04,0.22),M['pcb2'],0.015,parent=stepper)
text_obj('StepperLabel','STEPPER',(0.10,-0.10,0.48),0.11,M['kuning'],parent=stepper)
servo.scale=(1.25,1.25,1.25); stepper.scale=(1.2,1.2,1.2)
qmark = text_obj('TandaTanya','?',(0,-0.15,0.78),0.34,M['kuning'],parent=stepper)

# --- Breadboard vs PCB ---
bread = empty('BreadGroup',(0,0,0))
box('Breadboard',(0,0,0),(0.78,0.10,0.44),M['putih'],0.02,parent=bread)
for i in range(8):
    for j in range(3):
        cyl('Lubang',(-0.32+i*0.09,-0.06,-0.13+j*0.13),0.014,0.02,M['gelap'],(math.radians(90),0,0),parent=bread,verts=10)
wire('KabelLonggar1',(-0.25,-0.08,0.10),(-0.05,-0.30,0.34),M['kabelM'],0.02,parent=bread)
wire('KabelLonggar2',(0.05,-0.08,-0.05),(0.30,-0.32,0.22),M['kabelK'],0.02,parent=bread)
wire('KabelLepas',(0.28,-0.08,0.12),(0.52,-0.28,-0.18),M['kabelB'],0.02,parent=bread)
text_obj('BreadLabel','BREADBOARD',(0,-0.10,0.36),0.10,M['kuning'],parent=bread)

pcb = empty('PCBGroup',(0,0,0))
box('PCBBoard',(0,0,0),(0.78,0.05,0.46),M['pcb'],0.02,parent=pcb)
box('PCBChip',(-0.15,-0.05,0),(0.30,0.05,0.22),M['chip'],0.01,parent=pcb)
for i in range(6):
    cyl('Solder',(0.12+i*0.055,-0.05,-0.15),0.02,0.04,M['perak'],(math.radians(90),0,0),parent=pcb,verts=12)
wire('Jalur1',(-0.30,-0.045,0.12),(0.30,-0.045,0.12),M['emas'],0.012,parent=pcb)
wire('Jalur2',(-0.30,-0.045,-0.10),(0.25,-0.045,-0.10),M['emas'],0.012,parent=pcb)
text_obj('PCBLabel','PCB DISOLDER',(0,-0.08,0.38),0.10,M['kuning'],parent=pcb)

# --- ESP32 + penghitung langkah ---
esp = empty('ESPGroup',(0,0,0))
box('ESPBoard',(0,0,0),(0.66,0.04,0.44),M['pcb'],0.015,parent=esp)
box('ESPChip',(0,-0.05,0.02),(0.26,0.04,0.24),M['chip'],0.008,parent=esp)
for i in range(6):
    box('ESPPin',(-0.26+i*0.105,-0.01,-0.26),(0.035,0.03,0.08),M['emas'],0,parent=esp)
text_obj('ESPLabel','ESP32',(0,-0.06,0.36),0.13,M['kuning'],parent=esp)
counter = text_obj('Penghitung','LANGKAH: 0',(0.34,-0.55,2.04),0.17,M['kuning'])
harga = text_obj('Harga','Rp150-250 rb',(-0.35,-0.85,1.55),0.18,M['kuning'])
ok_text = text_obj('OKText','TEPAT!',(0.25,-0.85,1.38),0.20,M['hijau'])

# Lampu
def lampu(name, loc, energy, color, size):
    d = bpy.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.shape='DISK'; d.size=size
    o = bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(math.radians(55),0,math.radians(-25) if loc[0]<0 else math.radians(25)); return o
key = lampu('KeyHangat',(-2.1,-2.5,3.3),360,(1.0,0.82,0.60),1.8)
fill = lampu('FillDingin',(2.3,-2.0,1.9),190,(0.68,0.82,1.0),1.6)
rim = lampu('RimJendelaPagi',(1.9,1.9,3.0),330,(1.0,0.72,0.42),1.4)
praktis = lampu('LampuGantung',(-1.55,-0.4,2.45),90,(1.0,0.70,0.38),0.7)

cam_data = bpy.data.cameras.new('Kamera'); cam_data.lens = 34
cam_data.dof.use_dof = True; cam_data.dof.aperture_fstop = 4.0; cam_data.dof.focus_distance = 5.0
cam_data.clip_start = 0.05; cam_data.clip_end = 60
cam = bpy.data.objects.new('Kamera',cam_data); scene.collection.objects.link(cam); scene.camera = cam

# --- Pose deterministik ---
def clamp01(x): return max(0.0,min(1.0,x))
def ss(a,b,t):
    x = clamp01((t-a)/(b-a)); return x*x*x*(x*(x*6-15)+10)
def track(t, pts):
    if t <= pts[0][0]: return pts[0][1]
    for (t0,v0),(t1,v1) in zip(pts,pts[1:]):
        if t <= t1:
            k = ss(t0,t1,t)
            if isinstance(v0,(tuple,list)): return tuple(a+(b-a)*k for a,b in zip(v0,v1))
            return v0+(v1-v0)*k
    return pts[-1][1]
def pulse(t,a,b): return ss(a,(a+b)/2,t)*(1-ss((a+b)/2,b,t))
def flicker(t, c):
    # kedip listrik 1 detik di sekitar c: gelap di tengah
    return 1.0 - 0.88*pulse(t,c-0.45,c+0.45)

HID_L=(-3.4,-0.6,1.4); HID_R=(3.4,-0.6,1.4); HID_T=(0,-0.6,4.8)
def pose(sc):
    t = (sc.frame_current-1)/30.0
    # listrik kedip: hook 1.1, kabel 12.0, titik balik 18.6, solusi 22.6
    fl = flicker(t,1.15)*flicker(t,12.05)*flicker(t,18.65)*flicker(t,22.65)
    key.data.energy = 360*fl; fill.data.energy = 190*fl; rim.data.energy = 330*(0.30+0.70*fl); praktis.data.energy = 90*fl
    led_plug.scale = (fl,fl,1)
    # tray berputar: awal mangkuk0(isi) di depan; hook putar 60 -> mangkuk5 kosong di depan
    # tersangka1 putar lagi 60; tersangka2 putar 60; titik balik salah; solusi homing ke isi
    tray_rot = track(t,[(0,0),(1.25,0),(2.15,60),(6.9,60),(7.8,120),(11.2,120),(12.2,120),
                        (13.0,180),(17.6,180),(18.8,180),(19.7,240),(21.6,240),
                        (22.8,240),(24.2,360),(31,360)])
    tray.rotation_euler = (0,0,math.radians(tray_rot))
    # kucing: kepala, mata, ekor, makan di akhir
    eat = ss(24.6,25.2,t)*(1-ss(30.2,30.9,t))
    bob = eat*abs(math.sin(t*5.2))*14
    droop = track(t,[(0,0),(2.2,0),(3.0,16),(5.6,10),(9.4,14),(12.9,14),(15.8,8),
                     (20.2,12),(23.8,4),(24.6,34),(30.2,34),(31,6)])
    head.rotation_euler = (math.radians(droop+bob),0,math.radians(6*math.sin(t*0.9)*(1-eat)))
    blink = 1-0.9*max(pulse(t,4.4,4.75),pulse(t,14.6,14.95),pulse(t,27.4,27.75))
    sad = track(t,[(0,1),(2.4,1),(3.1,0.55),(23.8,0.55),(24.6,1),(31,1)])
    for e in eyes: e.scale=(0.045,0.03,0.06*blink*sad)
    tail.rotation_euler=(0,0,math.radians(16*math.sin(t*(2.2+3*eat))))
    cat.location=(-1.05+0.30*eat,-0.72,0.03*abs(math.sin(t*5.2))*eat)
    mv = pulse(t,2.55,4.35)+pulse(t,18.9,20.4)+pulse(t,29.9,30.9)
    meong.scale=(max(0.01,min(1,mv)),)*3
    # kartu tersangka 3.2-5.8, silang muncul setelah tersangka gugur
    for i,(g,x1,x2) in enumerate(cards):
        cx = -0.78+i*0.78
        g.location = track(t,[(0,(cx,-0.55,4.6)),(3.25,(cx,-0.55,4.6)),(3.85,(cx,-0.55,1.98)),
                              (5.75,(cx,-0.55,1.98)),(6.25,(cx,-0.55,4.6)),(31,(cx,-0.55,4.6))])
        cross_t = [9.35,12.85,20.15][i]
        cs = ss(cross_t,cross_t+0.35,t)*(1-ss(23.9,24.3,t)) if i<2 else ss(20.15,20.5,t)*(1-ss(23.9,24.3,t))
        # kartu 3 tidak disilang, dia pelakunya: tampil lagi 19.8-23.9 tanpa silang
        if i==2:
            g.location = track(t,[(0,(0.78,-0.55,4.6)),(3.25,(0.78,-0.55,4.6)),(3.85,(0.85,-0.55,1.98)),
                                  (5.75,(0.85,-0.55,1.98)),(6.25,(0.78,-0.55,4.6)),
                                  (19.7,(0.78,-0.55,4.6)),(20.15,(0.78,-0.55,4.6)),
                                  (23.8,(0.78,-0.55,4.6)),(24.25,(0.78,-0.55,4.6)),(31,(0.78,-0.55,4.6))])
            cs = 0
        x1.scale=(max(0.01,cs),1,1); x2.scale=(max(0.01,cs),1,1)
    # servo masuk tersangka1 lalu diganti stepper; pintu servo adegan 13.2-16
    servo.location = track(t,[(0,HID_L),(6.0,HID_L),(6.7,(-0.62,-0.85,1.52)),(7.7,(-0.62,-0.85,1.52)),
                              (8.35,HID_L),(31,HID_L)])
    servo_horn.rotation_euler=(0,0,math.radians(track(t,[(0,0),(6.7,0),(7.5,80),(31,80)])))
    stepper.location = track(t,[(0,HID_R),(8.0,HID_R),(8.65,(0.60,-0.85,1.55)),(9.55,(0.60,-0.85,1.55)),
                                (10.15,HID_R),(13.9,HID_R),(14.5,(0.60,-0.85,1.55)),(15.95,(0.60,-0.85,1.55)),
                                (16.45,HID_R),(31,HID_R)])
    qv = pulse(t,15.3,16.1)
    qmark.scale=(max(0.01,qv),)*3
    door.location = track(t,[(0,HID_L),(13.25,HID_L),(13.85,(-0.62,-0.82,1.45)),(15.9,(-0.62,-0.82,1.45)),
                             (16.5,HID_L),(31,HID_L)])
    # flap didorong lalu melawan balik
    door_flap.rotation_euler=(math.radians(track(t,[(0,0),(14.2,0),(14.7,-34),(15.15,5),(15.45,0),(31,0)])),0,0)
    # breadboard -> PCB
    bread.location = track(t,[(0,HID_L),(9.75,HID_L),(10.35,(-0.58,-0.85,1.52)),(11.15,(-0.58,-0.85,1.52)),
                              (11.7,HID_L),(31,HID_L)])
    pcb.location = track(t,[(0,HID_R),(11.35,HID_R),(11.95,(0.68,-0.85,1.52)),(12.55,(0.68,-0.85,1.52)),
                            (13.05,HID_R),(31,HID_R)])
    # ESP + penghitung
    esp.location = track(t,[(0,HID_L),(16.2,HID_L),(16.85,(-0.62,-0.85,1.55)),(18.55,(-0.62,-0.85,1.55)),
                            (19.05,HID_L),(31,HID_L)])
    esp.rotation_euler=(0,0,math.radians(6))
    cv = pulse(t,16.55,18.95)
    counter.scale=(max(0.01,cv),)*3
    if t < 17.4: counter.data.body='LANGKAH: 128'
    elif t < 18.35: counter.data.body='LANGKAH: 256'
    elif t < 19.0: counter.data.body='LANGKAH: ???'
    else: counter.data.body='LANGKAH: 0'
    # magnet + hall solusi 20.5-24.3, lalu menempel kecil di feeder
    magnet.location = track(t,[(0,HID_T),(20.55,HID_T),(21.25,(-0.52,-0.85,1.30)),
                               (22.4,(-0.52,-0.85,1.30)),(23.1,(0.25,-0.86,0.70)),
                               (31,(0.25,-0.86,0.70))])
    magnet.rotation_euler=(0,0,0)
    hall.location = track(t,[(0,HID_T),(20.75,HID_T),(21.45,(0.68,-0.85,1.28)),
                             (22.4,(0.68,-0.85,1.28)),(23.1,(0.62,-0.80,0.52)),
                             (31,(0.62,-0.80,0.52))])
    hall_led.scale=(0.5+0.5*ss(23.6,24.0,t),)*2+(1,)
    okv = pulse(t,23.9,25.1); ok_text.scale=(max(0.01,okv),)*3
    hv = ss(24.35,24.9,t)*(1-ss(28.2,28.7,t)); harga.scale=(max(0.01,hv),)*3
    # visibilitas grup melayang: hanya tampil di jendela adegannya
    def vis(obj, base, a, b):
        k = ss(a,a+0.30,t)*(1-ss(b-0.30,b,t)) if b < 31 else ss(a,a+0.30,t)
        obj.scale = (max(0.001,base*k),)*3
    for i,(g,_,_) in enumerate(cards): vis(g,1.0,3.25,6.25)
    vis(servo,1.25,6.0,8.35); vis(bread,1.0,9.75,11.7); vis(pcb,1.0,11.35,13.05)
    vis(door,1.0,13.25,16.5); vis(esp,1.0,16.2,19.05)
    k_step = max(ss(8.0,8.3,t)*(1-ss(9.85,10.15,t)), ss(13.9,14.2,t)*(1-ss(16.15,16.45,t)))
    stepper.scale = (max(0.001,1.2*k_step),)*3
    vis(magnet,1.30,20.55,31); vis(hall,1.25,20.75,31)
    # ===== KAMERA SINEMATIK: 12 shot, cut tiap 2-4 dtk, angle selalu berganti =====
    # (t0,t1, [(t,pos)...], [(t,target)...], lens, fstop)
    SHOTS = [
      (0.0,2.4,  [(0,(2.55,-6.2,3.10)),(2.4,(2.00,-5.30,2.55))], [(0,(-0.25,0.05,1.00)),(2.4,(-0.15,-0.05,0.92))], 28, 5.6),   # 1 wide establishing dapur pagi, push pelan
      (2.4,4.5,  [(2.4,(-1.58,-2.10,1.38)),(4.5,(-1.28,-1.72,1.14))], [(2.4,(0.32,-0.28,0.70)),(4.5,(0.25,-0.40,0.64))], 30, 3.2),  # 2 POV kucing rendah mendekati feeder
      (4.5,6.6,  [(4.5,(-2.20,-4.00,1.78)),(6.6,(-1.90,-3.62,1.88))], [(4.5,(0.05,-0.55,1.68)),(6.6,(0.0,-0.60,1.62))], 30, 4.0),   # 3 over-shoulder kucing -> kartu tersangka
      (6.6,9.4,  [(6.6,(-3.15,-3.65,2.00)),(8.0,(0.0,-4.75,1.85)),(9.4,(3.05,-3.75,1.75))], [(6.6,(0.0,-0.65,1.28)),(9.4,(0.10,-0.65,1.24))], 34, 4.0),  # 4 orbit komponen servo->stepper
      (9.4,13.4, [(9.4,(-2.65,-3.80,1.80)),(10.9,(-0.95,-4.20,1.95)),(12.1,(1.70,-3.55,2.55)),(13.4,(0.38,-1.00,4.90))],
                 [(9.4,(-0.35,-0.60,1.24)),(10.9,(-0.20,-0.60,1.20)),(12.1,(0.30,-0.35,0.95)),(13.4,(0.25,0.18,0.62))], 32, 4.5),  # 5 crane breadboard->PCB naik ke top-down piring
      (13.4,16.0,[(13.4,(0.60,-4.40,0.52)),(16.0,(-0.60,-4.05,0.74))], [(13.4,(-0.02,-0.70,1.34)),(16.0,(-0.08,-0.70,1.30))], 30, 3.5),  # 6 low-angle hero pintu servo + stepper
      (16.0,19.0,[(16.0,(-0.45,-4.65,2.10)),(19.0,(0.30,-4.05,1.95))], [(16.0,(-0.10,-0.65,1.68)),(19.0,(-0.02,-0.65,1.66))], 36, 3.2),  # 7 close-up ESP32 + penghitung langkah
      (19.0,20.6,[(19.0,(-0.52,-3.65,1.48)),(20.6,(-0.30,-3.18,1.30))], [(19.0,(-0.40,-0.50,0.78)),(20.6,(-0.36,-0.50,0.76))], 34, 2.8),  # 8 macro kotak kosong/kibble + wajah kucing
      (20.6,22.7,[(20.6,(-2.55,-3.55,1.66)),(21.65,(0.0,-4.35,1.56)),(22.7,(2.45,-3.65,1.50))], [(20.6,(0.12,-0.80,1.28)),(22.7,(0.15,-0.80,1.26))], 34, 3.2),  # 9 macro magnet + sensor Hall, orbit mikro
      (22.7,24.9,[(22.7,(1.95,-3.70,2.72)),(24.9,(1.00,-2.38,1.86))], [(22.7,(0.25,-0.20,0.72)),(24.9,(0.22,-0.32,0.70))], 38, 3.5),  # 10 dolly push-in piring mencari titik pulang
      (24.9,28.2,[(24.9,(-2.52,-3.38,1.30)),(28.2,(-2.16,-2.92,1.12))], [(24.9,(-0.50,-0.72,0.76)),(28.2,(-0.46,-0.74,0.74))], 40, 3.2),  # 11 payoff close-up kucing makan
      (28.2,31.0,[(28.2,(-2.00,-3.55,1.78)),(31.0,(-2.75,-6.25,3.05))], [(28.2,(-0.20,-0.10,0.95)),(31.0,(-0.10,0.05,1.00))], 28, 5.6),  # 12 pull-back wide loop
    ]
    shot = next((sh for sh in SHOTS if sh[0] <= t < sh[1]), SHOTS[-1])
    cam.location = track(t, shot[2])
    if shot is SHOTS[1]:  # handheld mikro sangat halus khusus POV kucing
        cam.location = (cam.location[0]+0.010*math.sin(t*6.3), cam.location[1],
                        cam.location[2]+0.008*math.sin(t*7.9+1.3))
    target = Vector(track(t, shot[3]))
    direction = target - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z','Y').to_euler()
    cam_data.lens = shot[4]; cam_data.dof.aperture_fstop = shot[5]
    cam_data.dof.focus_distance = max(0.3, direction.length)
    # label komponen melayang selalu menghadap kamera (tidak terbalik di angle mana pun)
    def hadap(obj):
        d = Vector(cam.location) - Vector(obj.location)
        obj.rotation_euler = (obj.rotation_euler[0], obj.rotation_euler[1], math.atan2(d.x, -d.y))
    for g,_,_ in cards: hadap(g)
    for g in (servo, stepper, bread, pcb, door): hadap(g)
    hadap(esp)
    if t < 22.4: hadap(magnet); hadap(hall)
    for tx in (counter, harga, ok_text, meong):
        d = Vector(cam.location) - Vector(tx.location)
        tx.rotation_euler = (math.radians(90), 0, math.atan2(d.x, -d.y))
bpy.app.handlers.frame_change_pre.append(pose)

argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
if '--engine' in args:
    scene.render.engine = args['--engine']
    if args['--engine'] == 'CYCLES':
        scene.cycles.device='CPU'; scene.cycles.samples=16; scene.cycles.use_denoising=True
if '--start' in args: scene.frame_start = int(args['--start'])
if '--end' in args: scene.frame_end = int(args['--end'])
if '--output' in args:
    out = args['--output']
    if not os.path.isabs(out): out = os.path.join(os.getcwd(), out)
    os.makedirs(out, exist_ok=True); scene.render.filepath = os.path.join(out,'f-####')
if TEST:
    scene.frame_set(int(os.environ.get('TEST_FRAME','60'))); pose(scene)
    bpy.ops.render.render(write_still=True); print('PREVIEW_OK', scene.render.filepath)
else:
    if not args.get('--output'):
        scene.render.filepath = os.path.join(os.getcwd(),'frames','f-####')
    os.makedirs(os.path.dirname(scene.render.filepath), exist_ok=True)
    bpy.ops.render.render(animation=True)
    print('RENDER_SELESAI', scene.frame_start, '-', scene.frame_end)
