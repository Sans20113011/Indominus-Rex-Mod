from rex_skeleton import *

def build_rex():
    M = Model()
    M.bone('root', None, (0,0,0))
    M.bone('body', 'root', (0,56,8))
    # ---- govde
    M.cube('body', (-14,41,-6), (28,30,32), 'torso', tag='pelvis')
    M.cube('body', (-15,40,-32), (30,28,28), 'torso', tag='belly')
    M.cube('body', (-17,40,-56), (34,38,28), 'torso', tag='chest')
    M.cube('body', (-11,76,-48), (22,4,18), 'torso', tag='withers')
    # ---- kuyruk
    tails = [(24,22,22,24),(20,19,22,46),(17,16,22,68),(14,14,22,90),(11,11,20,112),(8,8,18,132),(5,6,14,150)]
    trot = [1.5,2,2.5,3,3.5,4,4]
    for i,(w,h,d,z0) in enumerate(tails, 1):
        M.bone(f'tail{i}', 'body' if i == 1 else f'tail{i-1}', (0,61,z0), (trot[i-1],0,0))
        M.cube(f'tail{i}', (-w/2, 61-h/2, z0), (w,h,d), 'tail', tag=f'tail{i}')
    # ---- boyun / kafa
    M.bone('neck1','body',(0,66,-52),(-30,0,0));  M.cube('neck1',(-11,55,-70),(22,22,18),'neck')
    M.bone('neck2','neck1',(0,66,-70),(10,0,0));  M.cube('neck2',(-10,56,-86),(20,20,16),'neck')
    M.bone('neck3','neck2',(0,66,-86),(10,0,0));  M.cube('neck3',(-9,57,-100),(18,18,14),'neck')
    M.bone('head_look','neck3',(0,66,-100))
    M.bone('head','head_look',(0,66,-100),(8,0,0))
    M.cube('head',(-11,56,-124),(22,24,24),'head',tag='cranium')
    M.cube('head',(-12,56,-122),(24,10,14),'head',tag='cheek')
    M.cube('head',(-8,59,-148),(16,17,24),'snout',tag='snout')
    M.cube('head',(-7,61,-154),(14,13,6),'snout',tag='nose')
    M.cube('head',(-2,76,-148),(4,3,24),'head',tag='crest')
    for s in (1,-1):
        M.cube('head',(7 if s>0 else -12,79,-121),(5,5,18),'head',tag='brow')
        M.cube('head',(11 if s>0 else -12,70,-114),(1,3,4),'eye')
        M.cube('head',(7 if s>0 else -8,70,-153),(1,2,2),'nostril')
        for z in (-150,-143,-136,-129,-122):
            M.cube('head',(6 if s>0 else -8,54,z),(2,5,2),'tooth',tag='tooth_up')
    M.cube('head',(-3,56,-155),(2,5,2),'tooth'); M.cube('head',(1,56,-155),(2,5,2),'tooth')
    M.bone('jaw','head',(0,60,-108))
    M.cube('jaw',(-7,53,-148),(14,7,40),'jaw',tag='jaw_front')
    M.cube('jaw',(-9,50,-120),(18,10,14),'jaw',tag='jaw_rear')
    for s in (1,-1):
        for z in (-145,-138,-131,-124):
            M.cube('jaw',(4 if s>0 else -6,60,z),(2,4,2),'tooth',tag='tooth_low')
    # ---- sirt dikenleri
    def spike(bone, x, ytop, z, h, w=3, lean=-18, role='spike'):
        M.cube(bone,(x-w/2, ytop-1, z-w/2),(w,h,w),role,rot=(lean,0,0),rot_pivot=(x,ytop-1,z))
    for z in (-48,-40,-32):
        for x in (-5,5): spike('body', x, 78, z, 7)
    for z in (0,10,20):
        for x in (-4,4): spike('body', x, 71, z, 6)
    for bone,(ytop,z,h) in {'neck1':(77,-60,7),'neck2':(76,-78,6),'neck3':(75,-92,5)}.items():
        for x in (-4,4): spike(bone, x, ytop, z, h)
    for i,(w,h,d,z0) in enumerate(tails[:6],1):
        spike(f'tail{i}', 0, 61+h/2, z0+d/2, max(3, 8-i))
    for s in (1,-1): spike('head', 8*s, 84, -112, 6, lean=-25)
    # ---- kollar
    for s,sfx in ((1,'l'),(-1,'r')):
        def X(x0, w): return x0 if s>0 else -x0-w
        M.bone(f'arm_{sfx}','body',(18*s,64,-44),(-30,0,0))
        M.cube(f'arm_{sfx}',(X(14.5,7),50,-47.5),(7,14,7),'limb'); M.cube(f'arm_{sfx}',(X(14,8),60,-50),(8,10,12),'torso',tag='shoulder')
        M.bone(f'forearm_{sfx}',f'arm_{sfx}',(18*s,50,-44),(-30,0,0))
        M.cube(f'forearm_{sfx}',(X(15,6),38,-47),(6,12,6),'limb')
        M.bone(f'hand_{sfx}',f'forearm_{sfx}',(18*s,38,-44),(40,0,0))
        M.cube(f'hand_{sfx}',(X(14.5,7),31,-47.5),(7,7,7),'limb',tag='palm')
        for fx in (14.5,16.5,18.5):
            M.cube(f'hand_{sfx}',(X(fx,2),22,-45),(2,9,2),'limb',tag='finger')
            M.cube(f'hand_{sfx}',(X(fx,2),17,-45),(2,5,2),'claw',rot=(22,0,0),rot_pivot=(X(fx,2)+1,22,-44))
    # ---- bacaklar
    for s,sfx in ((1,'l'),(-1,'r')):
        def X(x0, w): return x0 if s>0 else -x0-w
        M.bone(f'thigh_{sfx}','root',(16*s,56,8),(-36,0,0))
        M.cube(f'thigh_{sfx}',(X(8,16),46,-5),(16,20,26),'limb',tag='thigh_up')
        M.cube(f'thigh_{sfx}',(X(9,14),34,-1),(14,16,18),'limb',tag='thigh_low')
        M.bone(f'shin_{sfx}',f'thigh_{sfx}',(16*s,34,8),(66,0,0))
        M.cube(f'shin_{sfx}',(X(10,12),12,2),(12,22,12),'limb')
        M.bone(f'meta_{sfx}',f'shin_{sfx}',(16*s,12,8),(-55,0,0))
        M.cube(f'meta_{sfx}',(X(11,10),-2,3),(10,14,10),'limb')
        M.bone(f'foot_{sfx}',f'meta_{sfx}',(16*s,-2,8),(25,0,0))
        M.cube(f'foot_{sfx}',(X(10,12),-8,1),(12,6,12),'limb',tag='heel')
        for tx,splay in ((8,9),(13,0),(18,-9)):
            sp = splay*(1 if s>0 else -1)
            M.cube(f'foot_{sfx}',(X(tx,5),-8,-14),(5,5,18),'limb',tag='toe',rot=(0,sp,0),rot_pivot=(X(tx,5)+2.5,-8,4))
            M.cube(f'foot_{sfx}',(X(tx+1,3),-8,-20),(3,4,6),'claw',rot=(18,sp,0),rot_pivot=(X(tx,5)+2.5,-4,-14))
    return M
