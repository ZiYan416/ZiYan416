"""Deterministic lunar relief and nebula textures, generated locally; no external artwork."""
from functools import lru_cache
from io import BytesIO
import base64
import numpy as np
from PIL import Image


def noise(rng, w, h, scales, weights):
    out = np.zeros((h,w), dtype=np.float32)
    for (sx,sy), weight in zip(scales,weights):
        grid = rng.random((sy,sx), dtype=np.float32)
        out += weight*np.asarray(Image.fromarray(grid).resize((w,h),Image.Resampling.BICUBIC))
    return out


def texture_uri(pixels):
    """Prefer smaller lossless WebP only after an exact RGBA round-trip.
    PNG remains the fallback for missing codecs or non-identical pixels.
    """
    im=Image.fromarray(pixels)
    buf=BytesIO(); im.save(buf,format='PNG',optimize=True)
    best=buf.getvalue(); mime='png'
    try:
        candidate=BytesIO()
        im.save(candidate,format='WEBP',lossless=True,quality=75,method=4,exact=True)
        encoded=candidate.getvalue()
        if len(encoded)<len(best):
            with Image.open(BytesIO(encoded)) as decoded:
                if np.array_equal(np.asarray(decoded.convert('RGBA')),pixels):
                    best=encoded; mime='webp'
    except (OSError,ValueError,KeyError):
        pass
    return f'data:image/{mime};base64,'+base64.b64encode(best).decode('ascii')


@lru_cache(maxsize=2)
def moon_texture(mode):
    n=640; rng=np.random.default_rng(416)
    yy,xx=np.mgrid[-1:1:complex(0,n),-1:1:complex(0,n)]
    rr=xx*xx+yy*yy; z=np.sqrt(np.maximum(0,1-rr))
    broad=noise(rng,n,n,[(7,7),(15,15),(32,32),(70,70)],[.46,.28,.17,.09])
    fine=noise(rng,n,n,[(42,42),(100,100),(225,225),(400,400)],[.45,.28,.18,.09])
    # Irregular dark maria; small-scale variations remain visible in the highlands.
    maria=np.clip((broad-.40)*4.0,0,1)
    albedo=.67-.25*maria+.20*(fine-.5)
    height=.012*(broad-.5)+.0045*(fine-.5)
    # Depressions, ejecta and raised rims at multiple scales. Each crater is localized.
    for i in range(1700):
        cx,cy=rng.uniform(-1,1,2)
        if cx*cx+cy*cy>.98:continue
        rad=float(np.clip(np.exp(rng.uniform(np.log(.008),np.log(.14))),.008,.14))
        if i<25:rad=float(rng.uniform(.055,.16))
        # Project circular craters to elliptical features near the limb.
        scale=max(.35,float(np.sqrt(max(0,1-cx*cx-cy*cy))))
        phi=np.arctan2(cy,cx); ca,sa=np.cos(phi),np.sin(phi)
        size=int(rad*n*1.3)+3; ix=int((cx+1)*(n-1)/2); iy=int((cy+1)*(n-1)/2)
        a,b=max(0,ix-size),min(n,ix+size+1); u,v=max(0,iy-size),min(n,iy+size+1)
        dx=xx[u:v,a:b]-cx;dy=yy[u:v,a:b]-cy
        d=np.sqrt(((dx*ca+dy*sa)/scale)**2+(-dx*sa+dy*ca)**2)/rad
        depth=rad*rng.uniform(.025,.075)
        height[u:v,a:b]+=depth*(-.85*np.exp(-(d/.68)**4)+.45*np.exp(-((d-.96)/.15)**2))
        albedo[u:v,a:b]+=rng.uniform(.018,.05)*np.exp(-((d-1.10)/.37)**2)-rng.uniform(.01,.055)*np.exp(-(d/.75)**4)
    gy,gx=np.gradient(height,2/(n-1),2/(n-1))
    nx=xx-gx*z;ny=yy-gy*z;nz=z;norm=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-8
    light=np.array([-.67,-.47,.58]);light/=np.linalg.norm(light)
    diffuse=np.clip((nx*light[0]+ny*light[1]+nz*light[2])/norm,0,1)
    # Slight earthshine retains the silhouette without making the shadow transparent.
    ambient=.055 if mode=='dark' else .21
    lum=np.clip(albedo*(ambient+1.13*diffuse**.78)+.018*(fine-.5),0,1)
    lum=np.clip(lum*1.15,0,1)**.87
    alpha=np.clip((1-np.sqrt(rr))*n/2+.5,0,1)
    rgb=np.stack([lum*.985,lum*.989,np.minimum(1,lum*1.015)],axis=-1)
    return texture_uri(np.dstack([rgb,alpha]).__mul__(255).astype(np.uint8))


@lru_cache(maxsize=8)
def nebula_texture(mode,w,h,variant='hero'):
    rng=np.random.default_rng(707 if variant=='hero' else 513)
    # Multi-octave dust band with warped, stratified contours; not a stock photograph.
    f=noise(rng,w,h,[(5,3),(13,7),(31,17),(67,34),(150,75)],[.30,.30,.20,.13,.07])
    g=noise(rng,w,h,[(7,4),(26,10),(90,35)],[.52,.32,.16])
    y,x=np.mgrid[0:1:complex(0,h),0:1:complex(0,w)]
    center=.73+.13*np.sin(x*6.4+.6)+.047*np.sin(x*15+1.5)+(g-.5)*.32
    d=(y-center)/(.075+.075*g)
    dust=np.exp(-d*d*.62)*np.clip((f-.23)*1.65,0,1)**1.8
    filament=np.exp(-((y-center+.052+.025*np.sin(x*24))/.019)**2)*np.clip((f-.30)*2,0,1)
    cloud=np.exp(-((y-center)/.23)**2)*np.maximum(f-.48,0)**1.35
    strength=(.25 if variant=='hero' else .14) if mode=='dark' else (.15 if variant=='hero' else .10)
    alpha=np.clip(strength*(.95*dust+.43*filament+1.3*cloud),0,.45)
    # Keep the text half quieter, but do not create a hard boundary.
    if variant=='hero':alpha*=.50+.50*np.clip((x-.16)*1.6,0,1)
    rgb=np.empty((h,w,3),np.float32);rgb[:]=([.73,.75,.82] if mode=='dark' else [.37,.41,.51])
    return texture_uri((np.dstack([rgb,alpha])*255).astype(np.uint8))
