import numpy as np, math
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from rex_skeleton import *

def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(c1, c2, t): return c1*(1-t)[..., None] + c2*t[..., None]

def pack(rects, W, pad=1):
    """rects: [(key, w, h)] -> {key:(x,y)}, toplam yukseklik (raf paketleme)"""
    order = sorted(rects, key=lambda r: (-r[2], -r[1]))
    x = y = rowh = 0; pos = {}
    for key, w, h in order:
        if x + w + pad > W: x = 0; y += rowh + pad; rowh = 0
        pos[key] = (x, y); x += w + pad; rowh = max(rowh, h)
    return pos, y + rowh + pad

class Fields:
    def __init__(self, W, H, seed=7):
        rng = np.random.default_rng(seed); self.W, self.H = W, H
        yy, xx = np.mgrid[0:H, 0:W]; pix = np.stack([xx.ravel()+0.5, yy.ravel()+0.5], 1)
        self.sc = {}
        for cell in (3.2, 4.6, 6.5):
            gx, gy = np.meshgrid(np.arange(-1, int(W/cell)+2), np.arange(-1, int(H/cell)+2))
            pts = np.stack([(gx.ravel()+rng.random(gx.size)*0.9)*cell, (gy.ravel()+rng.random(gy.size)*0.9)*cell], 1)
            d, idx = cKDTree(pts).query(pix, k=2)
            r = rng.random(len(pts))[idx[:, 0]].reshape(H, W)
            edge = np.clip((d[:, 1]-d[:, 0]).reshape(H, W)/(cell*0.35), 0, 1)
            self.sc[cell] = (r, edge)
        def lowf(sig): 
            n = gaussian_filter(rng.standard_normal((H, W)), sig); return (n-n.mean())/n.std()
        self.low1, self.low2, self.low3 = lowf(14), lowf(6), lowf(2.2)
        self.grain = rng.standard_normal((H, W))

COL = dict(back=np.array([122,114,106.]), flank=np.array([174,167,158.]), belly=np.array([216,210,200.]),
           dark=np.array([82,75,70.]), head_back=np.array([142,134,126.]), head_flank=np.array([184,177,168.]),
           mouth=np.array([160,74,78.]), tongue=np.array([190,98,104.]), gum=np.array([205,140,138.]))

def paint_face(F, atlas, x, y, w, h, fname, c):
    role = c['role']; tag = c['tag']
    sl = (slice(y, y+h), slice(x, x+w))
    cell = {'torso':4.6,'tail':4.6,'neck':3.2,'limb':3.2,'head':3.2,'snout':3.2,'jaw':3.2}.get(role, 3.2)
    r, edge = F.sc[cell]; r = r[sl]; edge = edge[sl]
    l1, l2, l3, gr = F.low1[sl], F.low2[sl], F.low3[sl], F.grain[sl]
    t = (np.mgrid[0:h, 0:w][0]+0.5)/h                  # 0 ust -> 1 alt (yan yuzler)
    headish = role in ('head', 'snout', 'jaw')
    back = COL['head_back'] if headish else COL['back']; flank = COL['head_flank'] if headish else COL['flank']
    if role in ('spike',):
        tt = np.clip(t, 0, 1)
        img = mix(np.array([92,84,78.]), np.array([182,175,164.]), smooth(0, 1, tt))
        img = img*(0.92+0.12*r[..., None]) + gr[..., None]*3
    elif role == 'claw':
        img = mix(np.array([38,32,30.]), np.array([96,86,78.]), smooth(0.4, 1, t)) + gr[..., None]*2
    elif role == 'tooth':
        img = mix(np.array([244,238,218.]), np.array([196,184,160.]), smooth(0.5, 1, t)) + gr[..., None]*2
    elif role == 'nostril':
        img = np.zeros((h, w, 3)) + np.array([34, 28, 28.])
    elif role == 'eye':
        img = np.zeros((h, w, 3)) + np.array([225,148,36.])
        if fname in ('east', 'west') and w >= 3:
            cx = w//2; img[:, cx:cx+max(1, w//3)] = np.array([18, 10, 10.])      # dikey bebek
        else: img *= 0.55
    else:
        if fname == 'up':
            img = mix(back, flank, np.clip(0.18+0.15*l2, 0, 1))
        elif fname == 'down':
            img = np.zeros((h, w, 3)) + COL['belly']
            if role in ('torso', 'tail', 'neck') and tag != 'withers': img *= (0.93+0.07*(np.mgrid[0:h,0:w][0] % 3 != 0))[..., None]
        else:
            tt = t
            img = mix(back, flank, smooth(0.0, 0.42, tt)); img = mix(img, COL['belly'], smooth(0.58, 1.0, tt))
        # koyu leke / bant (sirt ve ust yanlar)
        topmask = np.ones((h, w)) if fname == 'up' else (1-smooth(0.15, 0.60, t))
        patch = smooth(0.35, 1.0, l1+0.45*l2) * topmask
        img = mix(img, COL['dark']*(1.05 if not headish else 1.25), np.clip(patch*0.75, 0, 1))
        if role in ('torso', 'neck', 'tail') and fname in ('up', 'east', 'west'):
            u = np.mgrid[0:h, 0:w][1] + x
            band = smooth(0.55, 0.95, 0.5+0.5*np.sin(u*0.42 + l1*2.2)) * topmask
            img = mix(img, COL['dark']*1.15, np.clip(band*0.45, 0, 1))
    if role not in ('claw', 'tooth', 'nostril', 'eye'):
        lum = 0.88 + 0.22*r + 0.04*gr
        lum = lum * (0.82 + 0.18*edge)
        img = img * lum[..., None]
    # --- agiz ici / dudak cizgisi
    if role == 'snout' and fname == 'down':
        img = np.zeros((h, w, 3)) + COL['mouth']; img[:, :1] = COL['gum']; img[:, -1:] = COL['gum']
        img = img*(0.9+0.1*r[..., None])
    if role == 'jaw' and fname == 'up':
        img = np.zeros((h, w, 3)) + COL['mouth']*0.95
        cx0, cx1 = int(w*0.25), int(w*0.75); img[:, cx0:cx1] = COL['tongue']*(0.92+0.1*r[:, cx0:cx1, None])
        img[:, :1] = COL['gum']; img[:, -1:] = COL['gum']
    if role in ('snout',) and fname in ('east', 'west', 'north') and tag != 'nose':
        img[-1:, :] = np.array([58, 38, 38.])                                   # ust dudak cizgisi
    if role == 'snout' and tag == 'nose' and fname in ('east','west','north'): img[-1:, :] = np.array([58,38,38.])
    if role == 'jaw' and fname in ('east', 'west', 'north') and tag == 'jaw_front': img[:1, :] = np.array([58, 38, 38.])
    atlas[sl + (slice(0, 3),)] = np.clip(img, 0, 255).astype(np.uint8)
    atlas[sl + (3,)] = 255

def make_atlas(M, W=512):
    rects = []
    for c in M.all_cubes():
        w, h = uv_extent(c['size']); rects.append((id(c), w, h))
    pos, Hneed = pack(rects, W)
    H = 1 << (Hneed-1).bit_length()
    if H < 64: H = 64
    F = Fields(W, H)
    atlas = np.zeros((H, W, 4), np.uint8)
    uv = {}
    for c in M.all_cubes():
        u, v = pos[id(c)]; uv[id(c)] = (u, v)
        for fname in FACES:
            x, y, w, h = face_uv_rect(u, v, c['size'], fname)
            paint_face(F, atlas, int(x), int(y), int(w), int(h), fname, c)
    return atlas, uv, W, H
