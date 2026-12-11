"""Kucuk bir yazilim rasterleyici: modeli (dokulu veya duz renkli) onizlemek icin."""
import numpy as np, cv2, math
from rex_skeleton import *

FLAT = {'torso':(190,184,176),'tail':(180,174,166),'neck':(186,180,172),'head':(196,190,182),'snout':(196,190,182),
        'jaw':(190,184,176),'limb':(176,170,162),'spike':(120,112,104),'claw':(50,44,40),'tooth':(236,230,210),
        'eye':(230,150,40),'nostril':(40,30,30)}

def view_matrix(yaw, pitch):
    return Rx(pitch*DEG) @ Ry(yaw*DEG)

def render(M, uv=None, atlas=None, pose=None, yaw=90, pitch=10, size=(900,560), scale=2.4, center=(0,50,20), ss=2):
    W, H = size[0]*ss, size[1]*ss
    canvas = np.full((H, W, 3), 245, np.uint8)
    # zemin cizgisi
    V = view_matrix(yaw, pitch)
    faces = []
    for c in M.all_cubes():
        A, t = M.bone_affine(c['bone'], pose)
        fc = face_corners(c['origin'], c['size'], c['rot'], c['pivot'])
        for fname, pts in fc.items():
            P = pts @ A.T + t
            Q = (P - np.array(center)) @ V.T
            n = np.cross(Q[3]-Q[0], Q[1]-Q[0])
            if n[2] <= 0: continue
            nn = n/ (np.linalg.norm(n)+1e-9)
            faces.append((Q[:,2].mean(), Q, nn, c, fname))
    faces.sort(key=lambda f: f[0])
    L = np.array([-0.35, 0.75, 0.55]); L /= np.linalg.norm(L)
    sc = scale*ss
    for _, Q, nn, c, fname in faces:
        sh = 0.50 + 0.50*max(0.0, float(nn @ L))
        dst = np.stack([W/2 + Q[:,0]*sc, H*0.62 - Q[:,1]*sc], 1).astype(np.float32)
        if atlas is None or uv is None:
            col = np.array(FLAT.get(c['role'], (200,200,200)), float)*sh
            cv2.fillConvexPoly(canvas, dst.astype(np.int32), tuple(int(v) for v in col[::-1]), lineType=cv2.LINE_AA)
        else:
            u, v = uv[id(c)]; x, y, w, h = face_uv_rect(u, v, c['size'], fname)
            crop = atlas[int(y):int(y+h), int(x):int(x+w), :3]
            if crop.size == 0: continue
            src = np.float32([[0,0],[w,0],[0,h]]); d3 = dst[[0,1,3]]
            x0, y0 = np.floor(dst.min(0)).astype(int)-1; x1, y1 = np.ceil(dst.max(0)).astype(int)+2
            x0c, y0c, x1c, y1c = max(x0,0), max(y0,0), min(x1,W), min(y1,H)
            if x1c <= x0c or y1c <= y0c: continue
            Mx = cv2.getAffineTransform(src, d3 - np.float32([x0c, y0c]))
            roi = cv2.warpAffine(crop.astype(np.float32)*sh, Mx, (x1c-x0c, y1c-y0c), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
            mask = np.zeros((y1c-y0c, x1c-x0c), np.uint8)
            cv2.fillConvexPoly(mask, (dst - np.float32([x0c, y0c])).astype(np.int32), 255)
            reg = canvas[y0c:y1c, x0c:x1c]
            reg[mask > 0] = np.clip(roi[mask > 0][:, ::-1], 0, 255).astype(np.uint8)
    # zemin
    gy = int(H*0.62 + (0 - 0)*sc)
    img = cv2.resize(canvas, size, interpolation=cv2.INTER_AREA)
    return img

def save(img, path): cv2.imwrite(path, img)
