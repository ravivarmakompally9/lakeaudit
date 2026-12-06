import numpy as np
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
im=np.asarray(Image.open('c0_full.png')).astype(int); r,g,b=im[...,0],im[...,1],im[...,2]
q=np.load('tf.npy'); s=q[0]
gray=(r+g+b)/3
dark=(gray<110)&~((b-r)>60)&~((r-g)>60)            # black/brown pen lines, not blue FTL or red text/hatch
dark=nd.binary_dilation(dark,iterations=2)
# labels: positions read off the 1600-px view, x2.5 to full size; areas from HMDA's survey list (acres-guntas)
L={'10':(632,360,'03-02'),'11':(620,480,'05-19'),'12':(540,540,'00-17'),'13':(597,604,'02-02'),'14':(533,706,'05-36'),'15':(688,758,'05-23')}
lab,n=nd.label(~dark)
ac=lambda t:int(t.split('-')[0])+int(t.split('-')[1])/40
out=np.zeros(lab.shape,int)
for k,(x,y,a) in L.items():
    X,Y=int(x*2.5),int(y*2.5)
    win=lab[Y-15:Y+15,X-15:X+15]; vals,cnt=np.unique(win[win>0],return_counts=True); v=vals[np.argmax(cnt)]
    reg=nd.binary_fill_holes(lab==v); px=reg.sum(); m2=px*s*s
    print(f'survey {k:>3}: map {m2/4046.86:5.2f} ac  | HMDA list {ac(a):5.2f} ac ({a})  | ratio {m2/4046.86/ac(a):4.2f}  | touches edge {reg[0].any() or reg[-1].any() or reg[:,0].any() or reg[:,-1].any()}')
    out[reg]=int(k)
np.save('parcels.npy',out)
v=im.copy().astype(np.uint8); cols={10:(255,0,0),11:(0,160,0),12:(255,0,255),13:(0,0,255),14:(255,140,0),15:(0,200,200)}
for k,c in cols.items(): v[out==k]=(0.5*v[out==k]+0.5*np.array(c)).astype(np.uint8)
Image.fromarray(v).crop((900,500,2300,2300)).resize((700,900)).save('parcels.png')
