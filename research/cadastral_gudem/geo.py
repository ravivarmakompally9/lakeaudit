import csv,sys,numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from shapely.geometry import LineString
import shapely
sys.path.insert(0,'/Users/kompallyravivarma/Downloads/lakeaudit 4')
from lakeaudit.geo import utm_crs_for,to_utm
Image.MAX_IMAGE_PIXELS=None
im=np.asarray(Image.open('c0_full.png')).astype(int); H,W,_=im.shape; r,g,b=im[...,0],im[...,1],im[...,2]
blue=(b>140)&(r<90)&(g<130)&(b-r>80)
blue[:, int(W*0.72):]=False                       # drop the legend
ys,xs=np.nonzero(blue); print('blue px',len(xs))
R=list(csv.DictReader(open('/Users/kompallyravivarma/Downloads/lakeaudit 4/reference/hmda_ftl/vertices/1928.csv')))
pts=[(float(x['lon']),float(x['lat'])) for x in R]; utm=utm_crs_for(*pts[0]); line=to_utm(LineString(pts),utm)
smp=np.array([(p.x,p.y) for p in shapely.line_interpolate_point(line,np.arange(0,line.length,2.0))])
P=np.c_[xs,ys].astype(float); P=P[::3]
# initial guess: map pixel bbox of blue onto line bbox, north up (image y down)
s0=(smp[:,1].max()-smp[:,1].min())/(P[:,1].max()-P[:,1].min())
def tf(p,q):
    s,th,tx,ty=q; c,si=np.cos(th),np.sin(th); x=p[:,0]*s; y=-p[:,1]*s
    return np.c_[c*x-si*y+tx, si*x+c*y+ty]
q=[s0,0.0,smp[:,0].min()-P[:,0].min()*s0, smp[:,1].max()+P[:,1].min()*s0]
tree=cKDTree(smp)
for it in range(30):                             # ICP: blue pixels -> nearest point on HMDA's tabulated line
    Q=tf(P,q); d,i=tree.query(Q); keep=d<np.percentile(d,90)
    res=least_squares(lambda qq:(tf(P[keep],qq)-smp[i[keep]]).ravel(),q,loss='soft_l1',f_scale=3); q=res.x
Q=tf(P,q); d,_=tree.query(Q)
print('scale m/px %.3f  rotation %.2f deg  blue-line fit: median %.1f m, 90%% %.1f m'%(q[0],np.degrees(q[1]),np.median(d),np.percentile(d,90)))
np.save('tf.npy',np.r_[q,float(utm.to_epsg())])
