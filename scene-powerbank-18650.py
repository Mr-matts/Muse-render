# Powerbank Darurat 18650 — life hack DIY, Blender EEVEE sinematik multi-angle (12 shot)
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
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.view_settings.exposure = 0.15
TEST = os.environ.get('TEST_STILL') == '1'
if TEST:
    if os.environ.get('TEST_ENGINE'): scene.render.engine = os.environ['TEST_ENGINE']
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.light = 'STUDIO'
    scene.eevee.taa_render_samples = 2
    scene.render.resolution_x = 540; scene.render.resolution_y = 960
    scene.render.filepath = os.environ.get('PREVIEW_PATH', '/tmp/preview-powerbank.png')

world = bpy.data.worlds['World']; world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.028, 0.034, 0.045, 1.0); bg.inputs[1].default_value = 0.45

def mat(name, color, rough=0.55, metal=0.0, emis=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    if alpha < 1.0:
        m.surface_render_method = 'DITHERED'
    if emis is not None:
        b.inputs['Emission Color'].default_value = (*emis, 1.0)
        b.inputs['Emission Strength'].default_value = estr
    return m

M = {
 'meja': mat('Meja',(0.30,0.19,0.11),0.8), 'dinding': mat('Dinding',(0.16,0.24,0.27),0.92),
 'matras': mat('Matras',(0.07,0.26,0.24),0.9), 'peg': mat('Pegboard',(0.42,0.33,0.24),0.85),
 'gelap': mat('Gelap',(0.025,0.03,0.04),0.42,0.3), 'layar': mat('Layar',(0.02,0.05,0.09),0.25,0,(0.05,0.12,0.20),0.8),
 'bodiHP': mat('BodiHP',(0.10,0.11,0.14),0.35,0.6),
 'sel': mat('Sel18650',(0.10,0.38,0.34),0.4,0.25), 'sel2': mat('SelBiru',(0.10,0.24,0.52),0.4,0.25),
 'selRusak': mat('SelRusak',(0.45,0.30,0.12),0.7),
 'pcbBiru': mat('TP4056',(0.03,0.14,0.42),0.45), 'pcbHijau': mat('Booster',(0.02,0.30,0.16),0.45),
 'chip': mat('Chip',(0.018,0.018,0.022),0.35,0.2), 'emas': mat('Emas',(0.72,0.52,0.18),0.32,1.0),
 'perak': mat('Perak',(0.62,0.65,0.68),0.3,0.9),
 'label': mat('Label',(0.88,0.85,0.78),0.5,0,(0.5,0.48,0.42),0.55),
 'merah': mat('Merah',(0.62,0.08,0.05),0.45,0,(0.5,0.04,0.02),0.7),
 'hijau': mat('Hijau',(0.08,0.55,0.22),0.45,0,(0.05,0.5,0.18),1.0),
 'kuning': mat('Kuning',(0.85,0.55,0.10),0.45,0,(0.8,0.45,0.05),1.2),
 'putih': mat('Putih',(0.82,0.82,0.80),0.7), 'kulit': mat('Kulit',(0.62,0.42,0.30),0.75),
 'casing': mat('Casing',(0.16,0.20,0.26),0.4,0.1,alpha=0.82),
 'casingSolid': mat('CasingSolid',(0.13,0.17,0.23),0.45),
 'aksen': mat('Aksen',(0.72,0.34,0.08),0.5),
 'kabelM': mat('KabelMerah',(0.6,0.08,0.05),0.6), 'kabelH': mat('KabelHitam',(0.05,0.05,0.06),0.6),
 'led': mat('LED',(0.9,0.85,0.6),0.3,0,(1.0,0.85,0.45),2.2),
 'daun': mat('Daun',(0.10,0.34,0.16),0.85), 'mug': mat('Mug',(0.55,0.18,0.12),0.5),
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

# --- Set meja kerja life hack ---
box('Meja',(0,0,-0.07),(5.4,3.8,0.14),M['meja'],0.01)
box('Dinding',(0,1.35,1.7),(5.4,0.1,3.6),M['dinding'],0)
box('Matras',(0,-0.35,0.012),(3.4,2.0,0.024),M['matras'],0.01)
box('Pegboard',(-1.45,1.27,1.95),(1.7,0.06,1.5),M['peg'],0.02)
for ix in range(7):
    for iz in range(6):
        cyl('LubangPeg',(-2.05+ix*0.2,1.23,1.38+iz*0.2),0.018,0.03,M['gelap'],(math.radians(90),0,0),verts=10)
# jendela kanan
box('JendelaFrame',(1.55,1.28,2.2),(1.15,0.06,1.3),M['putih'],0.02)
box('JendelaKaca',(1.55,1.24,2.2),(1.0,0.03,1.15),mat('KacaPagi',(0.55,0.62,0.66),0.2,0,(0.40,0.47,0.50),0.32),0.01)
box('JendelaPalangV',(1.55,1.22,2.2),(0.05,0.04,1.15),M['putih'],0)
box('JendelaPalangH',(1.55,1.22,2.2),(1.0,0.04,0.05),M['putih'],0)
# rak toples komponen
box('Rak',(0.15,1.18,2.85),(1.5,0.16,0.05),M['meja'],0.01)
for i,c in enumerate([(0.6,0.3,0.1),(0.1,0.4,0.4),(0.5,0.5,0.2)]):
    cyl('Toples',(-0.35+i*0.45,1.15,3.08),0.15,0.42,mat(f'IsiToples{i}',c,0.6))
    cyl('TutupToples',(-0.35+i*0.45,1.15,3.32),0.16,0.06,M['gelap'])
# lampu meja kiri
cyl('KakiLampu',(-1.95,0.55,0.05),0.22,0.08,M['gelap'])
wire('LenganLampu1',(-1.95,0.55,0.08),(-1.75,0.35,1.15),M['gelap'],0.035)
wire('LenganLampu2',(-1.75,0.35,1.15),(-1.25,0.05,1.55),M['gelap'],0.035)
bpy.ops.mesh.primitive_cone_add(radius1=0.30,radius2=0.13,depth=0.42,location=(-1.18,0.0,1.62),
                                rotation=(math.radians(125),0,math.radians(-25)),vertices=24)
kap = bpy.context.object; kap.name='KapLampu'; kap.data.materials.append(M['aksen'])
sphere('Bohlam',(-1.10,-0.12,1.50),(0.10,0.10,0.10),M['led'])
# properti meja: obeng, mug, tanaman foreground
wire('ObengGagang',(1.55,-1.05,0.06),(1.85,-0.80,0.06),M['merah'],0.045)
wire('ObengBatang',(1.85,-0.80,0.06),(2.15,-0.58,0.06),M['perak'],0.018)
cyl('Mug',(-2.05,-1.15,0.22),0.20,0.44,M['mug'])
cyl('Kopi',(-2.05,-1.15,0.43),0.17,0.03,mat('Kopi',(0.12,0.06,0.03),0.3))
cyl('Pot',(2.15,-1.25,0.18),0.22,0.36,M['aksen'])
for i in range(7):
    a=i*0.9
    sphere('Daun',(2.15+0.22*math.cos(a),-1.25+0.22*math.sin(a),0.55+0.10*math.sin(i*2.1)),(0.20,0.07,0.10),M['daun'])

# --- HP (kiri, miring menghadap kamera) ---
phone = empty('HPGroup',(0,0,0))
box('BodiHP',(0,0,0),(0.62,0.07,1.24),M['bodiHP'],0.05,parent=phone)
box('LayarHP',(0,-0.045,0),(0.54,0.02,1.12),M['layar'],0.03,parent=phone)
batt_bar_bg = box('BarBateraiBG',(0,-0.065,0.18),(0.40,0.015,0.14),M['gelap'],0.01,parent=phone)
batt_bar = box('BarBaterai',(-0.17,-0.075,0.18),(0.04,0.015,0.10),M['merah'],0.008,parent=phone)
pct = text_obj('PersenHP','1%',(0,-0.08,0.42),0.24,M['label'],parent=phone)
text_obj('JamHP','21:47',(0,-0.08,-0.35),0.13,M['label'],parent=phone)
bolt = text_obj('Petir','⚡',(0.21,-0.08,0.17),0.12,M['kuning'],parent=phone)

# --- Powerbank rakitan (kanan-tengah, hero) ---
pb = empty('PowerbankGroup',(0,0,0))
box('CasingPB',(0,0,0),(1.05,0.34,0.72),M['casing'],0.07,parent=pb)
box('CasingTepi',(0,0.10,-0.30),(1.08,0.16,0.10),M['casingSolid'],0.03,parent=pb)
cells_pb = []
for i in range(3):
    c = cyl('SelPB',(-0.30+i*0.30,0.02,0.02),0.115,0.58,M['sel'] if i<2 else M['sel2'],
            (0,0,0),parent=pb)
    cells_pb.append(c)
    cyl('KutubSel',(-0.30+i*0.30,0.02,0.33),0.045,0.04,M['perak'],parent=pb)
box('StripLED',(0,-0.19,0.26),(0.70,0.03,0.09),M['led'],0.01,parent=pb)
box('PortUSB',(0.34,-0.19,-0.18),(0.22,0.04,0.10),M['gelap'],0.01,parent=pb)
for i in range(4):
    sphere('Indikator',( -0.30+i*0.14,-0.20,-0.18),(0.035,0.02,0.035),M['hijau'],parent=pb)
text_obj('LabelPB','POWERBANK DIY',(0,-0.20,0.02),0.105,M['label'],parent=pb)

# kabel bagus HP <-> powerbank (segmen lengkung)
cable_good = empty('KabelBagus',(0,0,0))
pts = [(-0.78,-0.62,0.16),(-0.45,-0.95,0.07),(-0.02,-1.05,0.07),(0.42,-0.92,0.10),(0.95,-0.68,0.34)]
for a,b in zip(pts,pts[1:]): wire('KabelBagusSeg',a,b,M['kabelH'],0.032,parent=cable_good)
box('ColokanHP',(-0.80,-0.60,0.18),(0.10,0.07,0.14),M['putih'],0.02,parent=cable_good)
box('ColokanPB',(0.97,-0.66,0.36),(0.12,0.08,0.10),M['putih'],0.02,parent=cable_good)
# kabel jelek tipis berjumbai
cable_bad = empty('KabelJelek',(0,0,0))
pts2 = [(-0.78,-0.62,0.16),(-0.40,-0.80,0.35),(0.05,-0.70,0.12),(0.50,-0.95,0.30),(0.95,-0.68,0.34)]
for a,b in zip(pts2,pts2[1:]): wire('KabelJelekSeg',a,b,M['kabelM'],0.014,parent=cable_bad)
for i in range(5):
    wire('Jumbai',(0.05,-0.70,0.12),(0.05+0.09*math.cos(i*1.3),-0.70+0.07*math.sin(i*1.3),0.12+0.08*math.sin(i)),M['emas'],0.006,parent=cable_bad)

# --- Komponen melayang ---
def make_cell(name, material):
    g = empty(name,(0,0,0))
    cyl('SelBodi',(0,0,0),0.14,0.78,material,(0,math.radians(90),0),parent=g)
    cyl('SelKutub',(0.41,0,0),0.055,0.05,M['perak'],(0,math.radians(90),0),parent=g)
    cyl('SelRing',(-0.36,0,0),0.145,0.07,M['putih'],(0,math.radians(90),0),parent=g)
    text_obj('SelLabel','18650',(0,-0.15,0),0.13,M['label'],parent=g)
    return g
cell_good = make_cell('SelBagusGroup',M['sel'])
cell_bad = make_cell('SelKembungGroup',M['selRusak'])
# sel kembung: bodi membengkak
for o in cell_bad.children:
    if o.name.startswith('SelBodi'): o.scale=(1.25,1.25,1.0)
cross1 = box('Silang1',(0,-0.20,0),(0.85,0.03,0.09),M['merah'],0.01,rot=(0,math.radians(28),0),parent=cell_bad)
cross2 = box('Silang2',(0,-0.20,0),(0.85,0.03,0.09),M['merah'],0.01,rot=(0,math.radians(-28),0),parent=cell_bad)
volt = text_obj('Voltase','3,7V',(0.52,-0.85,2.08),0.19,M['kuning'])
volt5 = text_obj('Voltase5','5V',(0.52,-0.85,2.08),0.23,M['hijau'])

def make_board(name, material, label, chipname):
    g = empty(name,(0,0,0))
    box('Board',(0,0,0),(0.82,0.05,0.52),material,0.02,parent=g)
    box('ChipBoard',(-0.14,-0.05,0.02),(0.30,0.05,0.24),M['chip'],0.01,parent=g)
    cyl('Induktor',(0.24,-0.07,-0.10),0.10,0.09,M['gelap'],(math.radians(90),0,0),parent=g)
    box('PortBoard',(0.30,-0.06,0.16),(0.20,0.06,0.12),M['perak'],0.01,parent=g)
    for i in range(5):
        cyl('SolderB',(-0.32+i*0.13,-0.05,-0.20),0.022,0.04,M['emas'],(math.radians(90),0,0),parent=g,verts=10)
    sphere('LEDBoard',(-0.32,-0.07,0.17),(0.035,0.02,0.035),M['merah'],parent=g)
    sphere('LEDBoard2',(-0.20,-0.07,0.17),(0.035,0.02,0.035),M['hijau'],parent=g)
    text_obj('BoardLabel',label,(0,-0.09,0.40),0.115,M['label'],parent=g)
    text_obj('ChipLabel',chipname,(-0.14,-0.09,0.02),0.07,M['label'],parent=g)
    return g
tp = make_board('TP4056Group',M['pcbBiru'],'TP4056 PROTEKSI','TP4056')
boost = make_board('BoosterGroup',M['pcbHijau'],'BOOSTER 5V','MT3608')
# perisai proteksi
shield = empty('PerisaiGroup',(0,0,0))
sphere('Perisai',(0,0,0),(0.20,0.07,0.27),mat('PerisaiMat',(0.15,0.45,0.55),0.3,0.2,alpha=0.55),parent=shield)
text_obj('PerisaiLabel','BMS',(0,-0.13,0),0.16,M['label'],parent=shield)

# kipas mini payoff
fan = empty('KipasGroup',(0,0,0))
cyl('KakiKipas',(0,0,-0.42),0.16,0.08,M['gelap'],parent=fan)
wire('TiangKipas',(0,0,-0.40),(0,0,-0.05),M['gelap'],0.035,parent=fan)
bpy.ops.mesh.primitive_torus_add(major_radius=0.34,minor_radius=0.028,location=(0,0,0.28),
                                 rotation=(math.radians(90),0,0),major_segments=36,minor_segments=10)
ring = bpy.context.object; ring.name='RingKipas'; ring.data.materials.append(M['putih']); parent_to(ring,fan)
blades = empty('BalingKipas',(0,0,0.28),parent=fan)
for i in range(3):
    b = box('Baling',(0.16*math.cos(i*2.09),-0.02,0.28+0.16*math.sin(i*2.09)),(0.30,0.02,0.15),M['aksen'],0.03,
            rot=(0,-i*2.09,0),parent=blades)
sphere('HubKipas',(0,-0.03,0.28),(0.09,0.06,0.09),M['gelap'],parent=fan)

# tangan POV foreground (jari-jari bawah frame, blur semu via DOF)
hands = empty('TanganPOV',(0,0,0))
for side in (-1,1):
    sphere('Telapak',(side*1.35,0,-0.25),(0.55,0.35,0.30),M['kulit'],parent=hands)
    for i in range(4):
        cyl('Jari',(side*(1.02+i*0.20),0.28,-0.02+0.05*math.sin(i)),0.085,0.55,M['kulit'],
            (math.radians(72),0,math.radians(side*8)),parent=hands)
    cyl('Jempol',(side*0.78,0.22,0.12),0.095,0.5,M['kulit'],
        (math.radians(60),0,math.radians(side*38)),parent=hands)

harga = text_obj('Harga','Rp50-80 rb',(0.72,-0.95,1.78),0.17,M['kuning'])
warn = text_obj('Peringatan','JANGAN DITINGGAL!',(0.15,-0.95,2.05),0.19,M['merah'])

def lampu(name, loc, energy, color, size):
    d = bpy.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.shape='DISK'; d.size=size
    o = bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(math.radians(55),0,math.radians(-25) if loc[0]<0 else math.radians(25)); return o
key = lampu('KeyHangat',(-2.1,-2.5,3.3),380,(1.0,0.82,0.60),1.8)
fill = lampu('FillDingin',(2.3,-2.0,1.9),200,(0.68,0.82,1.0),1.6)
rim = lampu('RimJendela',(1.9,1.9,3.0),340,(1.0,0.72,0.42),1.4)
praktis = lampu('LampuMejaLight',(-1.1,-0.3,1.55),110,(1.0,0.70,0.38),0.7)
ledlight_data = bpy.data.lights.new('LEDStripLight','POINT'); ledlight_data.energy=0; ledlight_data.color=(1.0,0.85,0.5)
ledlight = bpy.data.objects.new('LEDStripLight',ledlight_data); scene.collection.objects.link(ledlight)
ledlight.location=(0.75,-1.0,0.85)

cam_data = bpy.data.cameras.new('Kamera'); cam_data.lens = 34
cam_data.dof.use_dof = True; cam_data.dof.aperture_fstop = 4.0; cam_data.dof.focus_distance = 5.0
cam_data.clip_start = 0.05; cam_data.clip_end = 60
cam = bpy.data.objects.new('Kamera',cam_data); scene.collection.objects.link(cam); scene.camera = cam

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

HID_L=(-3.6,-0.6,1.5); HID_R=(3.6,-0.6,1.5); HID_T=(0,-0.6,5.0); HID_B=(0,-0.6,-2.2)
def pose(sc):
    t = (sc.frame_current-1)/30.0
    # HP: persen naik di payoff
    pct_val = int(track(t,[(0,1),(17.5,1),(21,12),(25,26),(31,38)]))
    pct.data.body = f'{pct_val}%'
    pct.data.materials[0] = M['merah'] if pct_val < 5 else M['hijau']
    bw = 0.04 + 0.34*clamp01(pct_val/40)
    batt_bar.scale = (bw/0.04,1,1); batt_bar.location = (-0.20+bw/2,-0.075,0.18)
    batt_bar.data.materials[0] = M['merah'] if pct_val < 5 else M['hijau']
    charging = ss(17.8,18.4,t)
    bolt.scale = (max(0.01,charging*(0.85+0.15*math.sin(t*9))),)*3
    phone.rotation_euler = (math.radians(-18+3*math.sin(t*0.7)),0,math.radians(8))
    phone.location = (-1.05,-0.55,0.62+0.015*math.sin(t*1.3))
    # powerbank hero: masuk hook, melayang halus, casing menutup di payoff
    pb.location = (0.75,-0.45,0.55+0.02*math.sin(t*1.1+1))
    pb.rotation_euler = (0,0,math.radians(track(t,[(0,-6),(3,-2),(21,-2),(24,4),(31,2)])))
    led_on = ss(21.5,22.2,t)
    ledlight.data.energy = 14*led_on
    # kabel: jelek tampil 13.5-17.5, bagus sebelum & sesudah
    bad = pulse(t,13.4,17.6); good = 1-bad
    cable_bad.scale = (max(0.01,bad),)*3; cable_good.scale = (max(0.01,good),)*3
    # sel bagus & kembung adegan 3.2-7
    cell_good.location = track(t,[(0,HID_L),(3.3,HID_L),(4.0,(-0.42,-0.85,1.55)),(6.9,(-0.42,-0.85,1.55)),(7.6,HID_L),(31,HID_L)])
    cell_bad.location = track(t,[(0,HID_R),(3.6,HID_R),(4.3,(0.72,-0.85,1.55)),(6.6,(0.72,-0.85,1.55)),(7.3,(0.72,-0.85,-1.2)),(7.6,(0,2.6,-1.2)),(31,(0,2.6,-1.2))])
    cs = ss(5.2,5.6,t); cross1.scale=(max(0.01,cs),1,1); cross2.scale=(max(0.01,cs),1,1)
    # TP4056 + perisai 7-10.5
    tp.location = track(t,[(0,HID_R),(7.1,HID_R),(7.8,(0.48,-0.85,1.55)),(10.4,(0.48,-0.85,1.55)),(11.1,HID_R),(31,HID_R)])
    shield.location = track(t,[(0,HID_T),(8.3,HID_T),(9.0,(1.18,-0.85,1.48)),(10.4,(1.18,-0.85,1.48)),(11.1,HID_T),(31,HID_T)])
    # booster + voltase 10.5-14
    boost.location = track(t,[(0,HID_L),(10.6,HID_L),(11.3,(0.35,-0.85,1.55)),(13.9,(0.35,-0.85,1.55)),(14.6,HID_L),(31,HID_L)])
    v1 = pulse(t,10.9,12.3); volt.scale=(max(0.01,v1),)*3
    v5 = pulse(t,12.3,14.2); volt5.scale=(max(0.01,v5),)*3
    # kipas payoff 24+
    fan.scale=(1.25,1.25,1.25)
    fan.location = track(t,[(0,(3.4,-0.55,0.55)),(23.8,(3.4,-0.55,0.55)),(24.6,(1.80,-0.55,0.62)),(31,(1.80,-0.55,0.62))])
    blades.rotation_euler = (0,math.radians((t*540*ss(24.8,25.6,t))%360),0)
    hv = pulse(t,21.8,25.2); harga.scale=(max(0.01,hv),)*3
    wv = pulse(t,25.4,28.6); warn.scale=(max(0.01,wv),)*3
    # tangan POV hanya shot 2 & 11 (foreground)
    hand_v = max(pulse(t,2.2,4.6), pulse(t,24.7,27.0))
    hands.location = (0,-2.55+2.2*(1-hand_v),0.62)
    hands.scale = (max(0.01,hand_v*0.72),)*3
    # ===== KAMERA SINEMATIK 12 shot =====
    SHOTS = [
      (0.0,2.4,  [(0,(2.2,-5.3,2.65)),(2.4,(1.45,-4.25,2.15))], [(0,(-0.1,0.0,0.95)),(2.4,(-0.2,-0.2,0.85))], 26, 5.6),      # wide meja kerja push-in
      (2.4,4.6,  [(2.4,(-0.1,-3.5,1.6)),(4.6,(-0.4,-3.0,1.4))], [(2.4,(-0.75,-0.5,0.95)),(4.6,(-0.6,-0.55,1.1))], 36, 3.2),  # POV tangan ke HP 1%
      (4.6,7.0,  [(4.6,(-2.5,-3.9,2.0)),(7.0,(-1.9,-3.4,1.85))], [(4.6,(0.15,-0.7,1.45)),(7.0,(0.2,-0.7,1.45))], 38, 3.5),   # close sel bagus vs kembung
      (7.0,9.2,  [(7.0,(2.4,-3.8,1.95)),(9.2,(1.7,-3.3,1.8))], [(7.0,(0.45,-0.7,1.5)),(9.2,(0.55,-0.7,1.5))], 38, 3.5),      # TP4056 dari kanan
      (9.2,10.8, [(9.2,(1.2,-4.2,1.4)),(10.8,(1.0,-3.7,1.5))], [(9.2,(0.65,-0.75,1.45)),(10.8,(0.75,-0.8,1.48))], 44, 2.8),  # macro perisai BMS
      (10.8,13.2,[(10.8,(-2.6,-3.3,2.1)),(12.0,(0.0,-3.9,1.9)),(13.2,(2.4,-3.2,1.8))], [(10.8,(0.2,-0.7,1.4)),(13.2,(0.3,-0.7,1.4))], 38, 4.0),  # orbit booster 3,7->5V
      (13.2,15.6,[(13.2,(0.35,-3.7,0.65)),(15.6,(-0.15,-3.3,0.9))], [(13.2,(0.30,-0.7,0.8)),(15.6,(0.18,-0.7,0.85))], 34, 3.2),  # low angle kabel jelek drop
      (15.6,17.8,[(15.6,(-0.2,-1.9,4.2)),(17.8,(0.05,-1.5,4.4))], [(15.6,(-0.12,-0.32,0.3)),(17.8,(-0.02,-0.28,0.3))], 24, 4.5), # top-down meja ganti kabel
      (17.8,20.2,[(17.8,(1.7,-3.4,1.3)),(20.2,(1.25,-2.8,1.15))], [(17.8,(-0.75,-0.55,0.85)),(20.2,(-0.9,-0.55,0.9))], 65, 2.8),  # macro layar HP ngecas
      (20.2,22.6,[(20.2,(-1.9,-3.0,1.5)),(22.6,(-1.4,-2.6,1.65))], [(20.2,(0.6,-0.55,0.85)),(22.6,(0.7,-0.55,0.9))], 40, 3.5),  # over-shoulder casing+lampu
      (22.6,25.0,[(22.6,(2.2,-3.8,2.6)),(25.0,(1.2,-2.4,1.6))], [(22.6,(0.5,-0.3,0.8)),(25.0,(0.65,-0.4,0.85))], 38, 3.5),    # dolly hero powerbank+harga
      (25.0,31.0,[(25.0,(-2.0,-3.2,1.6)),(28.0,(-2.4,-4.5,2.2)),(31.0,(-2.6,-5.6,2.7))], [(25.0,(0.2,-0.3,0.95)),(31.0,(-0.1,0.0,0.95))], 26, 5.6),  # payoff kipas+lampu pull-back loop
    ]
    shot = next((sh for sh in SHOTS if sh[0] <= t < sh[1]), SHOTS[-1])
    cam.location = track(t, shot[2])
    if shot is SHOTS[1]:
        cam.location = (cam.location[0]+0.012*math.sin(t*6.1), cam.location[1],
                        cam.location[2]+0.009*math.sin(t*7.7+1.2))
    target = Vector(track(t, shot[3]))
    direction = target - Vector(cam.location)
    cam.rotation_euler = direction.to_track_quat('-Z','Y').to_euler()
    cam_data.lens = shot[4]; cam_data.dof.aperture_fstop = shot[5]
    cam_data.dof.focus_distance = max(0.3, direction.length)
    def hadap(obj):
        d = Vector(cam.location) - Vector(obj.location)
        obj.rotation_euler = (0,0,math.atan2(d.x,-d.y))
    for g in (cell_good, cell_bad, tp, boost, shield): hadap(g)
    for tx in (volt, volt5, harga, warn):
        d = Vector(cam.location) - Vector(tx.location)
        tx.rotation_euler = (math.radians(90),0,math.atan2(d.x,-d.y))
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
