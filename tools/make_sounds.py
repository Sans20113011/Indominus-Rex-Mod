import subprocess, numpy as np, os
from scipy.io import wavfile
from scipy.signal import resample_poly
SR=44100
up="/mnt/user-data/uploads/"
def load(path):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float32).copy()
def cut(x,a,b): return x[int(a*SR):int(b*SR)].copy()
def fade(x,fin=0.01,fout=0.08):
    x=x.copy(); n=len(x)
    i=min(int(fin*SR),n); o=min(int(fout*SR),n)
    if i>0: x[:i]*=np.linspace(0,1,i)
    if o>0: x[-o:]*=np.linspace(1,0,o)
    return x
def pitch(x,factor):  # tape-style: factor<1 lower+longer
    from fractions import Fraction
    f=Fraction(1/factor).limit_denominator(50)
    return resample_poly(x,f.numerator,f.denominator).astype(np.float32)
def norm(x,peak=0.89):
    m=np.abs(x).max(); return x*(peak/m) if m>0 else x
def save(name,x):
    x=np.clip(x,-1,1)
    wavfile.write(f"wav/{name}.wav",SR,(x*32767).astype(np.int16))
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"wav/{name}.wav","-ac","1","-ar","44100","-c:a","libvorbis","-q:a","5",f"sounds_out/{name}.ogg"],check=True)
    print(f"{name}.ogg  {len(x)/SR:.2f}s")

foot=load(up+"Dinosaur_Footsteps_Sound_Effect_HD.mp3")
run =load(up+"Dinosaur_Running_sound_effect_FANMADE.mp3")
r1  =load(up+"indominus-rex-roar-1.mp3")
r5  =load(up+"indominus-roar-05.mp3")

# --- adimlar (her olay ~1 sn, aralarinda sessizlik var)
for i,(a,b) in enumerate([(0.45,1.55),(2.20,3.30),(3.95,5.05),(5.65,6.80)],1):
    save(f"step_{i}", fade(norm(cut(foot,a,b)),0.005,0.18))
# --- kosu (surekli, guclu darbelerden kes)
for i,p in enumerate([0.34,1.51,7.26,10.08,17.12],1):
    if i>4: break
    save(f"run_{i}", fade(norm(cut(run,p-0.04,p+0.62)),0.004,0.12))
# --- kukremeler
roar1=cut(r1,0.20,3.35); roar1=fade(norm(roar1),0.03,0.35); save("roar_1",roar1)
roar2=fade(norm(r5),0.02,0.30); save("roar_2",roar2)
# --- hurt / death / bite
save("hurt_1", fade(norm(pitch(cut(r5,0.0,0.95),0.95)),0.005,0.25))
save("hurt_2", fade(norm(pitch(cut(r1,0.25,1.25),1.0)),0.005,0.25))
save("death",  fade(norm(pitch(cut(r1,0.20,3.35),0.86)),0.02,0.6))
save("bite",   fade(norm(pitch(cut(r5,0.0,0.65),0.92)),0.003,0.15))
