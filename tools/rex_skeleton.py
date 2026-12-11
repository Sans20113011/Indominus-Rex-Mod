"""Indominus Rex - skeleton / cubes / forward kinematics / GeckoLib geo export.
Koordinatlar: Y yukari, on = -Z, kuyruk = +Z. 1 blok = 16 birim.
Rotasyon: Bedrock/GeckoLib kurali (pozitif X = burun asagi / uzuv geriye)."""
import numpy as np, math, json

DEG = math.pi / 180.0
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rot_matrix(rot):               # GeckoLib: ic degerler (-x, -y, +z), Z*Y*X sirasi
    rx, ry, rz = rot
    return Rz(rz*DEG) @ Ry(-ry*DEG) @ Rx(-rx*DEG)

class Model:
    def __init__(self):
        self.bones = {}; self.order = []
    def bone(self, name, parent, pivot, rot=(0,0,0)):
        self.bones[name] = dict(name=name, parent=parent, pivot=np.array(pivot, float),
                                rot=np.array(rot, float), cubes=[])
        self.order.append(name)
    def cube(self, bone, lo, size, role, rot=None, rot_pivot=None, tag=''):
        self.bones[bone]['cubes'].append(dict(origin=np.array(lo, float), size=tuple(int(s) for s in size),
            role=role, rot=None if rot is None else np.array(rot, float),
            pivot=None if rot_pivot is None else np.array(rot_pivot, float), tag=tag, bone=bone))
    def all_cubes(self):
        for b in self.order:
            for c in self.bones[b]['cubes']: yield c
    # ---- FK
    def chain(self, name):
        out = []
        while name is not None:
            out.append(name); name = self.bones[name]['parent']
        return out[::-1]
    def bone_affine(self, name, pose=None):
        """tasarim uzayi noktasini pozlanmis noktaya ceviren (A, t)"""
        A = np.eye(3); t = np.zeros(3)
        for b in self.chain(name):                     # kok -> yaprak
            B = self.bones[b]; P = B['pivot']
            rot = B['rot'].copy(); pos = np.zeros(3)
            if pose and b in pose:
                rot = rot + np.array(pose[b].get('rot', (0,0,0)), float)
                pos = np.array(pose[b].get('pos', (0,0,0)), float)
            R = rot_matrix(rot)
            # L(x) = R (x-P) + P + pos ; toplam = onceki ∘ L
            A2 = A @ R; t2 = A @ (P + pos - R @ P) + t
            A, t = A2, t2
        return A, t
    def cube_corners(self, c):
        o = c['origin']; s = np.array(c['size'], float)
        pts = np.array([[o[0]+dx*s[0], o[1]+dy*s[1], o[2]+dz*s[2]] for dx in (0,1) for dy in (0,1) for dz in (0,1)])
        if c['rot'] is not None:
            R = rot_matrix(c['rot']); p = c['pivot']
            pts = (pts - p) @ R.T + p
        return pts
    def posed_cube_points(self, c, pose=None):
        A, t = self.bone_affine(c['bone'], pose)
        return self.cube_corners(c) @ A.T + t

# ------------------------------------------------------------------------------------
FACES = ['north', 'south', 'east', 'west', 'up', 'down']
def face_corners(o, size, rot=None, pivot=None):
    """her yuz icin [TL,TR,BR,BL] (dokuda dik gorunecek sirada)"""
    x0, y0, z0 = o; w, h, d = size; x1, y1, z1 = x0+w, y0+h, z0+d
    F = {
     'north': [(x1,y1,z0),(x0,y1,z0),(x0,y0,z0),(x1,y0,z0)],
     'south': [(x0,y1,z1),(x1,y1,z1),(x1,y0,z1),(x0,y0,z1)],
     'east' : [(x1,y1,z1),(x1,y1,z0),(x1,y0,z0),(x1,y0,z1)],
     'west' : [(x0,y1,z0),(x0,y1,z1),(x0,y0,z1),(x0,y0,z0)],
     'up'   : [(x1,y1,z1),(x0,y1,z1),(x0,y1,z0),(x1,y1,z0)],
     'down' : [(x1,y0,z0),(x0,y0,z0),(x0,y0,z1),(x1,y0,z1)],
    }
    out = {}
    for k, v in F.items():
        pts = np.array(v, float)
        if rot is not None:
            R = rot_matrix(rot); pts = (pts - pivot) @ R.T + pivot
        out[k] = pts
    return out
def face_uv_rect(u, v, size, face):
    w, h, d = size
    return {'north': (u+d, v+d, w, h), 'south': (u+2*d+w, v+d, w, h), 'east': (u, v+d, d, h),
            'west': (u+d+w, v+d, d, h), 'up': (u+d, v, w, d), 'down': (u+d+w, v, w, d)}[face]
def uv_extent(size):
    w, h, d = size; return (2*d + 2*w, d + h)

# ------------------------------------------------------------------------------------
def build_rex():
    M = Model()
    M.bone('root', None, (0,0,0))
    M.bone('body', 'root', (0,56,8))
    # ---- govde
    M.cube('body', (-13,42,-6), (26,28,32), 'torso', tag='pelvis')
    M.cube('body', (-14,41,-32), (28,26,28), 'torso', tag='belly')
    M.cube('body', (-16,41,-56), (32,35,28), 'torso', tag='chest')
    M.cube('body', (-10,74,-46), (20,4,16), 'torso', tag='withers')
    # ---- kuyruk
    tails = [(22,20,22,51,24),(18,18,22,52,46),(16,16,22,53,68),(14,14,22,54,90),(10,10,20,56,112),(8,8,18,57,132),(4,6,14,58,150)]
    trot = [1.5,2,2.5,3,3.5,4,4]
    for i,(w,h,d,y0,z0) in enumerate(tails, 1):
        M.bone(f'tail{i}', 'body' if i == 1 else f'tail{i-1}', (0,61,z0), (trot[i-1],0,0))
        M.cube(f'tail{i}', (-w/2, y0, z0), (w,h,d), 'tail', tag=f'tail{i}')
    # ---- boyun / kafa
    M.bone('neck1','body',(0,66,-52),(-30,0,0));  M.cube('neck1',(-10,56,-70),(20,20,18),'neck')
    M.bone('neck2','neck1',(0,66,-70),(10,0,0));  M.cube('neck2',(-9,57,-86),(18,18,16),'neck')
    M.bone('neck3','neck2',(0,66,-86),(10,0,0));  M.cube('neck3',(-8,58,-100),(16,16,14),'neck')
    M.bone('head_look','neck3',(0,66,-100));
    M.bone('head','head_look',(0,66,-100),(8,0,0))
    M.cube('head',(-10,57,-124),(20,22,24),'head',tag='cranium')
    M.cube('head',(-7,60,-148),(14,16,24),'snout',tag='snout')
    M.cube('head',(-6,62,-154),(12,12,6),'snout',tag='nose')
    M.cube('head',(-2,76,-146),(4,3,22),'head',tag='crest')
    for s in (1,-1):
        x0 = 6 if s>0 else -11
        M.cube('head',(x0,78,-120),(5,4,16),'head',tag='brow')
        ex = 10 if s>0 else -11
        M.cube('head',(ex,70,-114),(1,3,4),'eye')
        nx = 6 if s>0 else -7
        M.cube('head',(nx,70,-152),(1,2,2),'nostril')
        for z in (-150,-143,-136,-129,-122):
            tx = 5 if s>0 else -7
            M.cube('head',(tx,55,z),(2,5,2),'tooth',tag='tooth_up')
    M.cube('head',(-3,57,-154),(2,5,2),'tooth'); M.cube('head',(1,57,-154),(2,5,2),'tooth')
    M.bone('jaw','head',(0,60,-108))
    M.cube('jaw',(-6,54,-148),(12,6,40),'jaw',tag='jaw_front')
    M.cube('jaw',(-8,52,-120),(16,8,14),'jaw',tag='jaw_rear')
    for s in (1,-1):
        for z in (-145,-138,-131,-124):
            tx = 3 if s>0 else -5
            M.cube('jaw',(tx,60,z),(2,4,2),'tooth',tag='tooth_low')
    # ---- sirt dikenleri
    def spike(bone, x, ytop, z, h, w=3, lean=-18, role='spike'):
        M.cube(bone,(x-w/2, ytop-1, z-w/2),(w,h,w),role,rot=(lean,0,0),rot_pivot=(x,ytop-1,z))
    for z in (-48,-40,-32):
        for x in (-5,5): spike('body', x, 76, z, 7)
    for z in (0,10,20):
        for x in (-4,4): spike('body', x, 70, z, 6)
    for bone,(ytop,z,h) in {'neck1':(76,-60,7),'neck2':(75,-78,6),'neck3':(74,-92,5)}.items():
        for x in (-4,4): spike(bone, x, ytop, z, h)
    for i,(ytop,z,h) in enumerate([(71,34,7),(70,56,7),(69,78,6),(68,100,5),(66,122,4),(65,140,3)],1):
        spike(f'tail{i}', 0, ytop, z, h)
    for s in (1,-1):
        spike('head', 8*s, 82, -112, 6, lean=-25)
    # ---- kollar
    for s,sfx in ((1,'l'),(-1,'r')):
        def X(x0, w): return x0 if s>0 else -x0-w
        M.bone(f'arm_{sfx}','body',(17*s,64,-44),(-30,0,0))
        M.cube(f'arm_{sfx}',(X(14,6),50,-47),(6,14,6),'limb'); M.cube(f'arm_{sfx}',(X(13,8),60,-50),(8,10,12),'torso',tag='shoulder')
        M.bone(f'forearm_{sfx}',f'arm_{sfx}',(17*s,50,-44),(-30,0,0))
        M.cube(f'forearm_{sfx}',(X(15,5),38,-46.5),(5,12,5),'limb')
        M.bone(f'hand_{sfx}',f'forearm_{sfx}',(17*s,38,-44),(40,0,0))
        M.cube(f'hand_{sfx}',(X(14,6),31,-47),(6,7,6),'limb',tag='palm')
        for fx in (14,16,18):
            M.cube(f'hand_{sfx}',(X(fx,2),22,-45),(2,9,2),'limb',tag='finger')
            M.cube(f'hand_{sfx}',(X(fx,2),17,-45),(2,5,2),'claw',rot=(22,0,0),rot_pivot=(X(fx,2)+1,22,-44))
    # ---- bacaklar
    for s,sfx in ((1,'l'),(-1,'r')):
        def X(x0, w): return x0 if s>0 else -x0-w
        M.bone(f'thigh_{sfx}','root',(15*s,56,8),(-36,0,0))
        M.cube(f'thigh_{sfx}',(X(8,14),48,-4),(14,18,24),'limb',tag='thigh_up')
        M.cube(f'thigh_{sfx}',(X(9,12),34,0),(12,16,16),'limb',tag='thigh_low')
        M.bone(f'shin_{sfx}',f'thigh_{sfx}',(15*s,34,8),(66,0,0))
        M.cube(f'shin_{sfx}',(X(10,10),12,3),(10,22,10),'limb')
        M.bone(f'meta_{sfx}',f'shin_{sfx}',(15*s,12,8),(-55,0,0))
        M.cube(f'meta_{sfx}',(X(11,8),-2,4),(8,14,8),'limb')
        M.bone(f'foot_{sfx}',f'meta_{sfx}',(15*s,-2,8),(25,0,0))
        M.cube(f'foot_{sfx}',(X(10,10),-8,2),(10,6,10),'limb',tag='heel')
        for tx,splay in ((9,8),(13,0),(17,-8)):
            sp = splay*(1 if s>0 else -1)
            M.cube(f'foot_{sfx}',(X(tx,4),-8,-12),(4,5,16),'limb',tag='toe',rot=(0,sp,0),rot_pivot=(X(tx,4)+2,-8,4))
            M.cube(f'foot_{sfx}',(X(tx+1,2),-8,-17),(2,4,5),'claw',rot=(18,sp,0),rot_pivot=(X(tx,4)+2,-4,-12))
    return M

def ground_and_center(M, zshift=15.0):
    """ayaklar y=0'a otursun, govde merkezi z=0 olsun (tum koordinatlari kaydirir)"""
    ys = []
    for c in M.all_cubes():
        if c['bone'].startswith(('foot','meta')): ys.append(M.posed_cube_points(c)[:,1].min())
    dy = -min(ys); shift = np.array([0.0, dy, zshift])
    for B in M.bones.values():
        B['pivot'] = B['pivot'] + shift
        for c in B['cubes']:
            c['origin'] = c['origin'] + shift
            if c['pivot'] is not None: c['pivot'] = c['pivot'] + shift
    return shift

def export_geo(M, uv, tex_w, tex_h, path):
    bones = []
    for name in M.order:
        B = M.bones[name]; d = {'name': name}
        if B['parent']: d['parent'] = B['parent']
        d['pivot'] = [round(float(v), 4) for v in B['pivot']]
        if np.any(B['rot'] != 0): d['rotation'] = [round(float(v), 4) for v in B['rot']]
        cs = []
        for c in B['cubes']:
            e = {'origin': [round(float(v), 4) for v in c['origin']], 'size': list(c['size']),
                 'uv': list(uv[id(c)])}
            if c['rot'] is not None:
                e['pivot'] = [round(float(v), 4) for v in c['pivot']]; e['rotation'] = [round(float(v), 4) for v in c['rot']]
            cs.append(e)
        if cs: d['cubes'] = cs
        bones.append(d)
    geo = {'format_version': '1.12.0', 'minecraft:geometry': [{
        'description': {'identifier': 'geometry.indominus_rex', 'texture_width': tex_w, 'texture_height': tex_h,
                        'visible_bounds_width': 20, 'visible_bounds_height': 10, 'visible_bounds_offset': [0, 2.5, 0]},
        'bones': bones}]}
    with open(path, 'w') as f: json.dump(geo, f, indent=1)
