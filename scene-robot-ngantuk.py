# Robot Ngantuk ESP32 — episode penuh standar v2, Blender EEVEE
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
scene.view_settings.exposure = -0.12
TEST = os.environ.get('TEST_STILL') == '1'
if TEST:
    scene.eevee.taa_render_samples = 2
    scene.render.resolution_x = 540; scene.render.resolution_y = 960
    scene.render.filepath = os.environ.get('PREVIEW_PATH', '/tmp/preview-robot.png')

world = bpy.data.worlds['World']; world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.012, 0.018, 0.032, 1.0); bg.inputs[1].default_value = 0.55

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
 'meja': mat('Meja',(0.10,0.065,0.04),0.82), 'dinding': mat('Dinding',(0.028,0.042,0.06),0.92),
 'badan': mat('Badan',(0.02,0.115,0.135),0.42,0.12), 'gelap': mat('Gelap',(0.025,0.03,0.04),0.42,0.3),
 'layar': mat('Layar',(0.008,0.025,0.06),0.25,0,(0.02,0.09,0.22),0.9),
 'mata': mat('Mata',(0.15,0.55,0.75),0.3,0,(0.12,0.55,0.8),2.4),
 'pcb': mat('PCB',(0.02,0.24,0.14),0.45), 'pcb2': mat('PCB2',(0.03,0.10,0.30),0.45),
 'chip': mat('Chip',(0.018,0.018,0.022),0.35,0.2), 'emas': mat('Emas',(0.72,0.52,0.18),0.32,1.0),
 'led': mat('LED',(0.9,0.22,0.05),0.3,0,(0.9,0.18,0.03),3.5),
 'zzz': mat('Zzz',(0.55,0.72,0.95),0.5,0,(0.4,0.6,0.95),1.3),
 'oranye': mat('Oranye',(0.62,0.28,0.08),0.52), 'krem': mat('Krem',(0.72,0.66,0.55),0.7),
 'label': mat('Label',(0.85,0.82,0.75),0.5,0,(0.5,0.48,0.42),0.55),
 'sentuh': mat('Sentuh',(0.75,0.35,0.08),0.4,0,(0.8,0.32,0.05),1.2),
 'kaca': mat('Kaca',(0.35,0.45,0.5),0.15,0.1),
}

def box(name, loc, dims, material, bevel=0.02, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = o.modifiers.new('Bevel','BEVEL'); mod.width = bevel; mod.segments = 3
    o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def cyl(name, loc, radius, depth, material, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=28)
    o = bpy.context.object; o.name = name; o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); scene.collection.objects.link(o); o.location = loc
    if parent: parent_to(o, parent)
    return o

def parent_to(o, p):
    bpy.context.view_layer.update()
    o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()

def text_obj(name, body, loc, size, material, parent=None):
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90),0,0))
    o = bpy.context.object; o.name = name; o.data.body = body; o.data.size = size
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = 0.004
    o.data.materials.append(material)
    if parent: parent_to(o, parent)
    return o

# --- Set meja kerja miniatur redup ---
box('Meja',(0,0,-0.06),(4.6,3.2,0.12),M['meja'],0.01)
box('Dinding',(0,1.08,1.45),(4.6,0.1,3.1),M['dinding'],0)
for i in range(-5,6):
    for j in range(6):
        cyl('Peg',(i*0.42,1.01,0.35+j*0.42),0.016,0.03,M['gelap'],(math.radians(90),0,0))
box('Rak',(-1.35,0.82,1.95),(1.15,0.28,0.05),M['meja'],0.01)
for i,c in enumerate([(0.5,0.3,0.12),(0.15,0.35,0.3),(0.55,0.45,0.2)]):
    cyl('Toples',(-1.72+i*0.38,0.82,2.14),0.13,0.32,mat(f'Isi{i}',c,0.6))
    cyl('Tutup',(-1.72+i*0.38,0.82,2.32),0.14,0.05,M['gelap'])
box('KotakKomponen',(1.05,-0.55,0.11),(0.55,0.4,0.22),M['oranye'],0.03,(0,0,math.radians(-10)))
cyl('Obeng',(0.95,-0.95,0.035),0.035,0.55,M['oranye'],(math.radians(90),0,math.radians(35)))
box('MatPotong',(0,-0.75,0.008),(2.3,1.15,0.016),mat('Mat',(0.05,0.14,0.13),0.85),0.005)

# --- Robot ---
root = empty('RobotRoot',(0,0.05,0))
box('Badan',(0,0.05,0.42),(0.78,0.55,0.72),M['badan'],0.09,parent=root)
box('PanelDada',(0,-0.24,0.45),(0.42,0.04,0.34),M['gelap'],0.03,parent=root)
led = cyl('LEDDada',(0,-0.27,0.52),0.045,0.03,M['led'],(math.radians(90),0,0),parent=root)
box('KakiKiri',(-0.24,0.05,0.05),(0.30,0.48,0.10),M['gelap'],0.04,parent=root)
box('KakiKanan',(0.24,0.05,0.05),(0.30,0.48,0.10),M['gelap'],0.04,parent=root)
box('TanganKiri',(-0.52,0.05,0.45),(0.16,0.16,0.55),M['badan'],0.06,parent=root)
box('TanganKanan',(0.52,0.05,0.45),(0.16,0.16,0.55),M['badan'],0.06,parent=root)
kepala_pivot = empty('KepalaPivot',(0,0.05,0.80),parent=root)
box('Kepala',(0,0.05,1.15),(0.95,0.62,0.70),M['badan'],0.12,parent=kepala_pivot)
box('Layar',(0,-0.27,1.17),(0.72,0.04,0.48),M['layar'],0.05,parent=kepala_pivot)
mata_kiri = box('MataKiri',(-0.17,-0.30,1.20),(0.13,0.03,0.20),M['mata'],0.05,parent=kepala_pivot)
mata_kanan = box('MataKanan',(0.17,-0.30,1.20),(0.13,0.03,0.20),M['mata'],0.05,parent=kepala_pivot)
mulut = box('Mulut',(0,-0.30,0.98),(0.16,0.025,0.035),M['mata'],0.015,parent=kepala_pivot)
cyl('Antena',(0.30,0.05,1.64),0.022,0.32,M['gelap'],parent=kepala_pivot)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0.30,0.05,1.84))
bola = bpy.context.object; bola.name='BolaAntena'; bola.data.materials.append(M['oranye']); parent_to(bola,kepala_pivot)
sentuh = cyl('SensorSentuhKepala',(-0.22,0.02,1.52),0.13,0.035,M['sentuh'],parent=kepala_pivot)
bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.012, location=(-0.22,0.02,1.56), rotation=(0,0,0))
ripple = bpy.context.object; ripple.name='RippleSentuh'; ripple.data.materials.append(M['sentuh']); parent_to(ripple,kepala_pivot)

zzz = [text_obj(f'Z{i}','Z',(0.52+i*0.17,-0.15,1.55+i*0.24),0.16+i*0.06,M['zzz']) for i in range(3)]

# --- Komponen melayang ---
def board_group(name, dims, pcb_mat, label, label_size=0.11):
    g = empty(name,(0,0,0))
    box(name+'Board',(0,0,0),dims,pcb_mat,0.015,parent=g)
    box(name+'Chip',(0,-dims[1]/2-0.02,0.02),(dims[0]*0.38,0.04,dims[2]*0.5),M['chip'],0.008,parent=g)
    for i in range(6):
        box(name+'Pin',(-dims[0]/2+0.07+i*(dims[0]-0.14)/5,-0.01,-dims[2]/2-0.035),(0.035,0.03,0.07),M['emas'],0,parent=g)
    text_obj(name+'Label',label,(0,-0.06,dims[2]/2+0.14),label_size,M['label'],parent=g)
    return g

esp = board_group('ESP32',(0.62,0.04,0.40),M['pcb'],'ESP32-C3')
mpu = board_group('MPU',(0.46,0.04,0.32),M['pcb2'],'MPU6050',0.10)
oled = empty('OLED',(0,0,0))
box('OLEDBoard',(0,0,0),(0.62,0.04,0.42),M['gelap'],0.02,parent=oled)
box('OLEDScreen',(0,-0.035,0.03),(0.52,0.02,0.30),M['layar'],0.02,parent=oled)
box('OLEDMataKiri',(-0.13,-0.055,0.05),(0.10,0.02,0.15),M['mata'],0.035,parent=oled)
box('OLEDMataKanan',(0.13,-0.055,0.05),(0.10,0.02,0.15),M['mata'],0.035,parent=oled)
text_obj('OLEDLabel','OLED 128x64',(0,-0.06,0.36),0.10,M['label'],parent=oled)

# Timer stopwatch
timer = empty('Timer',(0,-0.35,2.05))
bpy.ops.mesh.primitive_torus_add(major_radius=0.30, minor_radius=0.028, location=(0,-0.35,2.05), rotation=(math.radians(90),0,0))
ring = bpy.context.object; ring.name='RingTimer'; ring.data.materials.append(M['oranye']); parent_to(ring,timer)
timer_text = text_obj('TimerText','5',(0,-0.42,2.05),0.34,M['label'],parent=timer)
timer_bar = box('TimerBar',(0,-0.40,1.66),(0.62,0.03,0.055),M['oranye'],0.02,parent=timer)
harga = text_obj('Harga','Rp150-200 rb',(0,-0.55,1.72),0.17,M['label'])

# Lampu
def lampu(name, loc, energy, color, size):
    d = bpy.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.shape='DISK'; d.size=size
    o = bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(math.radians(55),0,math.radians(-25) if loc[0]<0 else math.radians(25)); return o
lampu('KeyHangat',(-1.9,-2.3,3.1),260,(1.0,0.82,0.62),1.7)
lampu('FillDingin',(2.1,-1.9,1.7),170,(0.65,0.80,1.0),1.5)
lampu('Rim',(0.6,1.6,2.6),220,(0.55,0.75,1.0),1.2)

cam_data = bpy.data.cameras.new('Kamera'); cam_data.lens = 36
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

HID_L=(-1.9,-0.7,0.8); HID_R=(1.9,-0.7,0.8)
def pose(sc):
    t = (sc.frame_current-1)/30.0
    # Mata, kepala, badan
    eye = track(t,[(0,1),(0.9,1),(2.2,0.20),(3.2,0.07),(4.2,0.95),(7.6,0.95),(8.0,0.12),(8.35,0.95),
                   (12.2,0.95),(13.6,0.35),(15.2,0.07),(16.55,0.07),(16.85,1.0),(19.0,0.9),
                   (19.3,0.55),(20.3,0.55),(20.7,0.95),(25.6,0.9),(29.4,0.9),(30.4,0.18),(31,0.12)])
    eye_x = track(t,[(0,0),(20.4,0),(20.9,0.075),(21.7,0.075),(22.1,0),(31,0)])
    slant = track(t,[(0,0),(19.15,0),(19.45,0.5),(20.25,0.5),(20.6,0),(31,0)])
    for m,sgn in ((mata_kiri,-1),(mata_kanan,1)):
        m.scale=(1,1,max(0.05,eye)); m.location.x = sgn*0.17+eye_x
        m.rotation_euler=(0,0,sgn*slant)
    mulut.scale=(1,1,1); mulut.rotation_euler=(0,0,slant*0.4)
    mata_bsdf = M['mata'].node_tree.nodes['Principled BSDF']
    angry = slant*2
    mata_bsdf.inputs['Emission Color'].default_value = (0.12+0.8*angry,0.55-0.42*angry,0.8-0.68*angry,1)
    tilt = track(t,[(0,0),(0.9,0),(2.4,13),(3.6,17),(4.4,0),(12.2,0),(14.0,10),(15.6,16),
                    (16.6,16),(16.95,-3),(17.4,0),(25.6,0),(29.4,0),(30.5,13),(31,15)])
    kepala_pivot.rotation_euler=(math.radians(tilt),0,math.radians(track(t,[(0,0),(20.4,0),(20.9,-7),(21.7,-7),(22.2,0),(31,0)])))
    shake = math.sin(t*55)*0.035*pulse(t,19.15,20.3)
    root.location=(shake,0.05,0.05*pulse(t,16.6,17.15))
    root.rotation_euler=(0,0,shake*0.7+math.radians(track(t,[(0,0),(20.4,0),(20.9,-5),(21.7,-5),(22.2,0),(31,0)])))
    led.scale=(0.7+0.3*math.sin(t*4.2),0.7+0.3*math.sin(t*4.2),1)
    # Zzz saat tidur: hook, stopwatch, penutup loop
    zvis = max(pulse(t,1.8,4.1),pulse(t,14.2,16.6),ss(29.6,30.6,t))
    for i,z in enumerate(zzz):
        k = clamp01(zvis*1.4-i*0.22)
        z.scale=(max(0.01,k),)*3
        z.location=(0.52+i*0.17+0.05*math.sin(t*1.6+i),-0.15,1.55+i*0.24+0.10*((t*0.35+i*0.33)%1))
    # Komponen
    esp.location = track(t,[(0,HID_L),(3.95,HID_L),(4.7,(-0.68,-0.72,0.82)),(7.9,(-0.68,-0.72,0.82)),
                            (8.6,(-0.95,-0.85,0.30)),(21.8,(-0.95,-0.85,0.30)),(22.5,(-0.66,-0.88,0.58)),
                            (25.5,(-0.66,-0.88,0.58)),(26.2,(-1.05,-0.8,0.28)),(31,(-1.05,-0.8,0.28))])
    esp.rotation_euler=(math.radians(track(t,[(0,0),(7.9,0),(8.6,-68),(21.8,-68),(22.5,0),(25.5,0),(26.2,-68),(31,-68)])),0,math.radians(8))
    oled.location = track(t,[(0,HID_R),(8.25,HID_R),(9.0,(0.68,-0.72,0.88)),(11.9,(0.68,-0.72,0.88)),
                             (12.6,(1.0,-0.82,0.32)),(21.8,(1.0,-0.82,0.32)),(22.5,(0.0,-0.92,0.58)),
                             (25.5,(0.0,-0.92,0.58)),(26.2,(1.05,-0.8,0.30)),(31,(1.05,-0.8,0.30))])
    oled.rotation_euler=(math.radians(track(t,[(0,0),(11.9,0),(12.6,-68),(21.8,-68),(22.5,0),(25.5,0),(26.2,-68),(31,-68)])),0,math.radians(-8))
    mpu.location = track(t,[(0,HID_R),(18.9,HID_R),(19.5,(0.70,-0.72,0.80)),(21.8,(0.70,-0.72,0.80)),
                            (22.5,(0.66,-0.88,0.58)),(25.5,(0.66,-0.88,0.58)),(26.2,(1.15,-0.75,0.28)),(31,(1.15,-0.75,0.28))])
    mpu.rotation_euler=(0,0,math.radians(-8))
    # Timer + harga + sentuh
    tv = pulse(t,12.15,16.1); timer.scale=(max(0.01,tv),)*3
    timer_text.data.body = '5' if t < 14.1 else '10'
    timer_bar.scale=(max(0.02,ss(12.3,15.8,t)),1,1)
    hv = pulse(t,21.95,25.8); harga.scale=(max(0.01,hv),)*3
    rip = pulse(t,16.45,17.3)
    ripple.scale=(0.4+1.5*rip,0.4+1.5*rip,1)
    M['sentuh'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.0+3.0*rip
    # Kamera
    cam.location = track(t,[(0,(0.5,-5.9,1.75)),(3.9,(0.2,-5.1,1.6)),(8.2,(-0.35,-5.5,1.65)),
                            (12.2,(0.35,-4.7,1.55)),(16.0,(0.15,-5.3,1.7)),(18.9,(-0.3,-5.0,1.65)),
                            (21.9,(0.3,-5.6,1.7)),(25.7,(0,-5.9,1.75)),(31,(0.25,-5.2,1.62))])
    target = Vector(track(t,[(0,(0,0,0.92)),(8.2,(-0.15,0,0.85)),(12.2,(0.1,0,0.95)),
                             (21.9,(0,0,0.88)),(31,(0,0,0.92))]))
    direction = target - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z','Y').to_euler()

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
