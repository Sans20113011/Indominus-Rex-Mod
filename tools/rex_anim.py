"""Animasyonlar: yuruyus/kosu (2-kemikli IK ile), bekleme, isirma, kukreme -> GeckoLib animation.json"""
import math, json
import numpy as np
from rex_skeleton import DEG

L1, L2, L3 = 22.0, 22.0, 14.0
A1R, A2R, A3R = -36.0, 30.0, -25.0
HIP = np.array([56.0, 8.0])                    # (y, z) tasarim uzayi
def seg(a, L): a *= DEG; return np.array([-math.cos(a), math.sin(a)])*L
T_REST = HIP + seg(A1R, L1) + seg(A2R, L2) + seg(A3R, L3)

def leg_ik(T, a3):
    A = T - seg(a3, L3); v = A - HIP
    D = float(np.linalg.norm(v)); D = min(max(D, abs(L1-L2)+0.5), L1+L2-0.1)
    beta = math.degrees(math.atan2(v[1], -v[0]))
    g = math.degrees(math.acos(max(-1, min(1, (L1*L1 + D*D - L2*L2)/(2*L1*D)))))
    a1 = beta - g; K = HIP + seg(a1, L1); w = A - K
    return a1, math.degrees(math.atan2(w[1], -w[0]))

def leg_pose(p, S, Hgt, D, curl=14.0):
    z0, y0 = T_REST[1], T_REST[0]
    if p < D: z = z0 - S + 2*S*(p/D); y = y0; lift = 0.0
    else:
        u = (p-D)/(1-D); e = u*u*(3-2*u); z = z0 + S - 2*S*e; y = y0 + Hgt*math.sin(math.pi*u); lift = math.sin(math.pi*u)
    a3 = A3R + 18*lift
    a1, a2 = leg_ik(np.array([y, z]), a3)
    return {'rot_thigh': a1-A1R, 'rot_shin': (a2-a1)-(A2R-A1R), 'rot_meta': (a3-a2)-(A3R-A2R),
            'rot_foot': (curl*lift - a3) - (-A3R)}

def R(x=0, y=0, z=0): return {'rot': [x, y, z]}

def locomotion(t, T, S, Hgt, D, bob, lean, tail_amp, arm_back, roll):
    p = (t/T) % 1.0; pose = {}
    for sfx, ph in (('l', 0.0), ('r', 0.5)):
        lp = leg_pose((p+ph) % 1.0, S, Hgt, D)
        pose[f'thigh_{sfx}'] = R(lp['rot_thigh']); pose[f'shin_{sfx}'] = R(lp['rot_shin'])
        pose[f'meta_{sfx}'] = R(lp['rot_meta']); pose[f'foot_{sfx}'] = R(lp['rot_foot'])
    w = 2*math.pi*p
    pose['body'] = {'rot': [lean + 0.9*math.cos(2*w), 2.2*math.sin(w+0.6), roll*math.sin(w)],
                    'pos': [0, bob*math.cos(2*w - 2*math.pi*D), 0]}
    for i in range(1, 8):
        pose[f'tail{i}'] = R(0, tail_amp*(0.35+0.2*i)*math.sin(w - 0.55*i + math.pi), 0)
    for sfx, ph in (('l', math.pi), ('r', 0.0)):
        pose[f'arm_{sfx}'] = R(arm_back + 7*math.sin(w+ph)); pose[f'forearm_{sfx}'] = R(arm_back*0.6 + 5*math.sin(w+ph+0.8))
        pose[f'hand_{sfx}'] = R(3*math.sin(w+ph+1.4))
    return pose

def walk(t): return locomotion(t, 1.6, 11.0, 7.0, 0.62, 1.1, 0.0, 4.0, 0.0, 1.6)
def run(t):  return locomotion(t, 0.72, 20.0, 15.0, 0.38, 2.6, 6.0, 3.0, 22.0, 2.4)

def idle(t):
    T = 4.0; w = 2*math.pi*t/T; pose = {}
    pose['body'] = {'rot': [0.8*math.sin(w), 0, 0.5*math.sin(w+1.0)], 'pos': [0, 0.35*math.sin(w), 0]}
    for i in range(1, 8): pose[f'tail{i}'] = R(0, 3.0*(0.3+0.18*i)*math.sin(w - 0.5*i), 0)
    for sfx in ('l', 'r'):
        pose[f'arm_{sfx}'] = R(2.5*math.sin(w+0.4)); pose[f'forearm_{sfx}'] = R(3*math.sin(w+1.1)); pose[f'hand_{sfx}'] = R(2*math.sin(w+1.8))
    return pose

def keyed(table):
    """table: {bone: [deger...]} , times ile -> fonksiyon"""
    def f(t, times=table['_t']):
        pose = {}
        for b, vals in table.items():
            if b == '_t': continue
            pose[b] = R(float(np.interp(t, times, vals)))
        return pose
    return f
BITE_T = [0, 0.12, 0.25, 0.34, 0.41, 0.50, 0.70, 0.90]
bite = keyed({'_t': BITE_T,
    'neck1': [0,-9,-14,12,10,6,2,0], 'neck2': [0,-7,-10,10,8,4,1,0], 'neck3': [0,-5,-8,8,6,3,1,0],
    'head':  [0,-6,-12,8,4,2,0,0],  'jaw':   [0,22,40,44,0,3,0,0]})
ROAR_T = [0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.75, 2.0]
roar = keyed({'_t': ROAR_T,
    'neck1': [0,-8,-12,-12,-12,-11,-5,0], 'neck2': [0,-7,-10,-10,-10,-9,-4,0], 'neck3': [0,-5,-8,-8,-8,-7,-3,0],
    'head':  [0,-8,-16,-16,-16,-14,-6,0], 'jaw':   [0,8,48,44,50,46,14,0]})

ANIMS = {  # ad: (fonksiyon, uzunluk, dongu, ornek sayisi veya None=anahtar kareler)
 'idle': (idle, 4.0, True, 16), 'walk': (walk, 1.6, True, 24), 'run': (run, 0.72, True, 24),
 'bite': (bite, 0.9, False, BITE_T), 'roar': (roar, 2.0, False, ROAR_T)}

def fmt(t): s = f"{t:.4f}".rstrip('0').rstrip('.'); return s if '.' in s else s + '.0'
def r3(v): return [round(float(x), 3) for x in v]

def export_animations(path):
    out = {'format_version': '1.8.0', 'animations': {}}
    for name, (fn, length, loop, samples) in ANIMS.items():
        times = list(samples) if isinstance(samples, list) else [length*i/samples for i in range(samples+1)]
        bones = {}
        for t in times:
            for b, ch in fn(t).items():
                d = bones.setdefault(b, {})
                if 'rot' in ch: d.setdefault('rotation', {})[fmt(t)] = r3(ch['rot'])
                if 'pos' in ch: d.setdefault('position', {})[fmt(t)] = r3(ch['pos'])
        out['animations'][f'animation.indominus_rex.{name}'] = {'loop': bool(loop), 'animation_length': length, 'bones': bones}
    with open(path, 'w') as f: json.dump(out, f, indent=1)
    return out
