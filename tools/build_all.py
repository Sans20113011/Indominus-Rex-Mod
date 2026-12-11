import sys, os, shutil, json
sys.path.insert(0, '/home/claude/work/gen')
import numpy as np, cv2
from PIL import Image
from rex_build import build_rex
from rex_skeleton import *
from rex_preview import render
from rex_texture import make_atlas
import rex_anim as A

PROJ = '/home/claude/work/project/indominus-rex-mod'
RES = PROJ + '/src/main/resources/assets/indominusrex'
M = build_rex(); ground_and_center(M)
atlas, uv, TW, TH = make_atlas(M)
export_geo(M, uv, TW, TH, RES + '/geo/indominus_rex.geo.json')
Image.fromarray(atlas, 'RGBA').save(RES + '/textures/entity/indominus_rex.png', optimize=True)
A.export_animations(RES + '/animations/indominus_rex.animation.json')
for f in sorted(os.listdir('/home/claude/work/sounds_out')):
    name = f.replace('.ogg', '')
    shutil.copy('/home/claude/work/sounds_out/' + f, RES + '/sounds/entity/' + f)
print('tex', TW, TH, 'cubes', len(uv), 'png bytes', os.path.getsize(RES + '/textures/entity/indominus_rex.png'))

# ---- onizleme
def pf(f, t): return {b: {'rot': v.get('rot', (0,0,0)), 'pos': v.get('pos', (0,0,0))} for b, v in f(t).items()}
v1 = render(M, uv, atlas, yaw=90, pitch=6, size=(1000,420), scale=2.55, center=(0,50,20))
v2 = render(M, uv, atlas, yaw=148, pitch=12, size=(500,460), scale=3.0, center=(0,50,-10))
v3 = render(M, uv, atlas, pose=pf(A.roar, 0.9), yaw=62, pitch=8, size=(500,460), scale=3.0, center=(0,64,-70))
out = np.vstack([v1, np.hstack([v2, v3])])
cv2.imwrite('/home/claude/work/preview.png', out)
cv2.imwrite('/home/claude/work/atlas_view.png', cv2.resize(cv2.cvtColor(atlas, cv2.COLOR_RGBA2BGR), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST))
