# 전개도 실루엣과 3D 모델 실루엣 겹쳐 보기(측면·평면·정면·후면)
import json, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
REF='/home/claude/hero3/ref'
def refmask(f, th=48):
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); m=(a.mean(2)>th)|((a.max(2)-a.min(2))>45)
    m=nd.binary_opening(m,iterations=1); m=nd.binary_closing(m,iterations=2); m=nd.binary_fill_holes(m); lab,k=nd.label(m); sz=nd.sum(m,lab,range(1,k+1)); return a, lab==(np.argmax(sz)+1)
def model_mask(geo, proj, W, H, bounds):
    img=Image.new('L',(W,H),0); D=ImageDraw.Draw(img); (u0,u1),(v0,v1)=bounds
    for p in geo['parts']:
        if 'gap' in p['name']: continue
        V=np.array(p['vertices']); P=proj(V); X=(P[:,0]-u0)/(u1-u0)*(W-1); Y=(1-(P[:,1]-v0)/(v1-v0))*(H-1)
        for f in p['faces']: D.polygon([(X[i],Y[i]) for i in f],fill=255)
    return np.asarray(img)>0
for key in sys.argv[1:]:
    geo=json.load(open(f'/home/claude/hero3/out/{key}/geometry.json')); S=json.load(open(f'/home/claude/hero3/out/{key}/vehicle_master.json'))['dimensions']
    L,Wd,Ht=S['length'],S['width'],S['height']; tiles=[]
    views={ # 스펙 좌표 X(앞=-X) Y(오른쪽) Z(위)
     'left':  (lambda V: np.c_[V[:,0], V[:,2]], ((-L/2, L/2),(0,Ht)), 'side'),          # 전개도 측면: 왼쪽이 앞
     'top':   (lambda V: np.c_[V[:,0], -V[:,1]], ((-L/2, L/2),(-Wd/2,Wd/2)), 'top'),
     'front': (lambda V: np.c_[-V[:,1], V[:,2]], ((-Wd/2-0.12, Wd/2+0.12),(0,Ht)), 'front'),
     'rear':  (lambda V: np.c_[V[:,1], V[:,2]], ((-Wd/2-0.12, Wd/2+0.12),(0,Ht)), 'rear')}
    for vn,(proj,bnd,rf) in views.items():
        a,rm=refmask(f'{REF}/{key}_{rf}.png'); ys,xs=np.nonzero(rm); crop=rm[ys.min():ys.max()+1, xs.min():xs.max()+1]; rgb=a[ys.min():ys.max()+1, xs.min():xs.max()+1]
        H0,W0=crop.shape; sc=360/max(W0,H0)*1.6; Wt,Ht2=int(W0*sc),int(H0*sc)
        refm=np.asarray(Image.fromarray(crop.astype(np.uint8)*255).resize((Wt,Ht2)))>127
        # 모델 범위는 실루엣 경계(바닥=타이어 아래)와 맞춤
        mm=model_mask(geo, proj, Wt, Ht2, bnd)
        ys2,xs2=np.nonzero(mm); 
        if len(xs2): mm=np.asarray(Image.fromarray((mm[ys2.min():ys2.max()+1, xs2.min():xs2.max()+1]*255).astype(np.uint8)).resize((Wt,Ht2)))>127
        out=np.zeros((Ht2,Wt,3),np.uint8); out[...]=(18,22,28)
        out[refm & ~mm]=(230,80,80); out[mm & ~refm]=(80,160,255); out[mm & refm]=(225,230,236)
        iou=(mm&refm).sum()/max(1,(mm|refm).sum())
        im=Image.fromarray(out); D=ImageDraw.Draw(im); D.text((6,4),'%s %s  IoU %.2f'%(key,vn,iou),fill=(255,255,255))
        bg=Image.fromarray(rgb.astype(np.uint8)).resize((Wt,Ht2)); tiles.append((Image.blend(bg.convert('RGB'),im,0.55), iou, vn))
        print(key, vn, 'IoU %.3f'%iou)
    Wsum=sum(t[0].width for t in tiles)+10*len(tiles); Hm=max(t[0].height for t in tiles); S2=Image.new('RGB',(Wsum,Hm+4),(10,12,16)); x=0
    for t in tiles: S2.paste(t[0],(x,0)); x+=t[0].width+10
    S2.save(f'/home/claude/hero3/out/{key}/validation_overlay.png')
