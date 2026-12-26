#!/usr/bin/env python3
"""Smaller copies of photos for the places that show them small, plus a lossless re-pack of the originals.
Run by hand when a photo in the folders below is added or replaced (needs cwebp, jpegtran, Pillow, numpy); the results are committed,
the site build only reads them:  uv run --with pillow --with numpy python redesign/make_photo_sizes.py
Every copy must look like a clean resize of its original (structural match of the light values 0.985 or more) or its quality is raised."""
import io,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'images/w'
SETS=[('images/blog','*.jpg',(400,))]
REPACK=['images/blog/*.jpg']
def ssim(a,b):
    f=blur;ma,mb=f(a),f(b);va,vb,c=f(a*a)-ma*ma,f(b*b)-mb*mb,f(a*b)-ma*mb
    return float((((2*ma*mb+6.5025)*(2*c+58.5225))/((ma*ma+mb*mb+6.5025)*(va+vb+58.5225))).mean())
def blur(x,k=np.exp(-np.arange(-5,6)**2/(2*1.5**2))):
    k=k/k.sum();x=np.pad(x.astype(np.float64),5,mode='reflect')
    x=sum(w*x[:,i:x.shape[1]-10+i] for i,w in enumerate(k));return sum(w*x[i:x.shape[0]-10+i] for i,w in enumerate(k))
luma=lambda im:np.asarray(im.convert('L'),dtype=np.float64)
rgb=lambda b:np.asarray(Image.open(b).convert('RGB'),dtype=np.float32)
def repack(p):
    raw=p.read_bytes();new=subprocess.run(['jpegtran','-copy','icc','-optimize','-progressive',str(p)],capture_output=True,check=True).stdout
    a=Image.open(io.BytesIO(raw));assert a.getexif().get(274,1)==1,(p,'rotated by a tag')
    assert np.array_equal(rgb(io.BytesIO(raw)),rgb(io.BytesIO(new))),(p,'pixels changed')
    if len(new)<len(raw)*.98:p.write_bytes(new);return len(raw)-len(new)
    return 0
def copies(p,widths):
    im=Image.open(p);icc=im.info.get('icc_profile');im=im.convert('RGB');rows=[]
    for w in widths:
        if w>=im.width*.95:continue
        ref=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS);png=io.BytesIO();ref.save(png,'PNG',icc_profile=icc);r=luma(ref)
        for q in (84,87,90,93):
            b=subprocess.run(['cwebp','-quiet','-q',str(q),'-m','6','-sharp_yuv','-metadata','icc','-o','-','--','-'],input=png.getvalue(),capture_output=True,check=True).stdout
            db=ssim(luma(Image.open(io.BytesIO(b))),r)
            if db>=.985:break
        out=OUT/f'{p.stem.lower()}-{w}.webp';out.parent.mkdir(exist_ok=True);out.write_bytes(b);rows.append((out.name,q,round(db,4),len(b),p.stat().st_size))
    return rows
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex:
        saved=list(ex.map(repack,[p for g in REPACK for p in sorted(ROOT.glob(g))]));print('re-packed',sum(1 for s in saved if s),'originals, no pixel changed, saved KB',sum(saved)//1024)
        rows=[r for rs in ex.map(lambda t:copies(*t),[(p,w) for d,g,w in SETS for p in sorted((ROOT/d).glob(g))]) for r in rs]
    for w in (400,680,800):
        v=[r for r in rows if r[0].endswith(f'-{w}.webp')]
        if v:print(w,'copies',len(v),'average KB',sum(r[3] for r in v)//len(v)//1024,'original KB',sum(r[4] for r in v)//len(v)//1024,'lowest match',min(r[2] for r in v),'qualities',sorted({r[1] for r in v}))
    print('least alike',sorted(rows,key=lambda r:r[2])[:4]);small=[r for r in rows if r[3]>=r[4]*.85]
    for r in small:(OUT/r[0]).unlink()
    print('dropped, no smaller than the original:',len(small))
