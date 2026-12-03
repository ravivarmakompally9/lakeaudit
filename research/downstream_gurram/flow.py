import os; os.environ['AWS_NO_SIGN_REQUEST']='YES'; os.environ['GDAL_DISABLE_READDIR_ON_OPEN']='EMPTY_DIR'
import numpy as np, rasterio, heapq, json, csv, re, sys
from rasterio.windows import from_bounds
from scipy.ndimage import gaussian_filter, distance_transform_edt, minimum_filter
R=str(__import__('pathlib').Path(__file__).resolve().parents[2])+'/'
# ---- settings fixed before looking at any result
NRUN,SD,HAND,REACH,NEAR=100,1.5,3.0,400.0,3500.0      # runs, height noise m, height above path m, reach m, control radius m
B=(78.43,17.27,78.55,17.39)
u='/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N17_00_E078_00_DEM/Copernicus_DSM_COG_10_N17_00_E078_00_DEM.tif'
with rasterio.open(u) as s: w=from_bounds(*B,s.transform); Z=s.read(1,window=w).astype(float); T=s.window_transform(w)
H,W=Z.shape; dy=30.74*1.0; dx=29.5
rc=lambda la,lo:(int((la-T.f)/T.e),int((lo-T.c)/T.a))
G=[(float(r['lat']),float(r['lon'])+6) for r in csv.DictReader(open(R+'reference/hmda_ftl/vertices/4000.csv'))]  # sheet longitude 72 -> 78
a,b=np.array(G[-1]),np.array(G[0])              # ends of the dam (untabulated side)
d=np.array([b[0]-a[0],b[1]-a[1]]); n=np.array([abs(d[1]),0.0])
dam=[a+(b-a)*t+np.array([0.0011,0.0004]) for t in np.linspace(.05,.95,19)]   # ~120 m north-east/outside of the straight dam line
print('dam ends',a,b,'| dem at dam-side starts',[round(Z[rc(*p)],1) for p in dam][::6],'| lake bed median',round(float(np.median([Z[rc(*p)] for p in G])),1))
NB=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def route(z):
    par=np.full((H,W),-1,np.int64); done=np.zeros((H,W),bool); q=[]
    for i in range(H):
        for j in (0,W-1): q.append((z[i,j],i,j)); done[i,j]=True
    for j in range(1,W-1):
        for i in (0,H-1): q.append((z[i,j],i,j)); done[i,j]=True
    heapq.heapify(q)
    while q:
        h,i,j=heapq.heappop(q)
        for di,dj in NB:
            k,l=i+di,j+dj
            if 0<=k<H and 0<=l<W and not done[k,l]:
                done[k,l]=True; par[k,l]=i*W+j; heapq.heappush(q,(max(h,z[k,l]),k,l))
    return par
rng=np.random.default_rng(1); Zs=gaussian_filter(Z,0.7); P=np.zeros((H,W))
for r in range(NRUN):
    nz=gaussian_filter(rng.normal(0,1,(H,W)),1.5); nz*=SD/nz.std(); z=Zs+nz; par=route(z); zone=np.zeros((H,W),bool)
    for p in dam:
        i,j=rc(*p)
        while True:
            if zone[i,j]: break
            zone[i,j]=True; k=par[i,j]
            if k<0: break
            i,j=divmod(int(k),W)
    dist,(ii,jj)=distance_transform_edt(~zone,sampling=(dy,dx),return_indices=True)
    P+=((dist<=REACH)&(z-z[ii,jj]<=HAND))
P/=NRUN; HERE=str(__import__('pathlib').Path(__file__).resolve().parent)+'/'
pl=json.load(open(HERE+'places.json')); c=(a+b)/2
D=lambda la,lo:np.hypot((la-c[0])*110650,(lo-c[1])*106300)
NEWS=re.compile(r'hafiz baba|^baba nagar|naseeb|phool ?bagh|omer col|omar col|gulshan iq|yousuf|akbar nagar|parvat|indira nagar|^shivaji nagar|^rajiv nagar',re.I)
rows=[(D(x,y),n,x,y,float(P[rc(x,y)]),bool(NEWS.search(n))) for n,x,y in pl if D(x,y)<=NEAR and B[1]<x<B[3] and B[0]<y<B[2]]
rows.sort(); print('places within',NEAR,'m:',len(rows))
hit=[r for r in rows if r[5]]; ctl=[r for r in rows if not r[5]]
for r in hit: print('  NEWS  %-22s %5.0f m  in predicted zone in %3.0f%% of runs'%(r[1],r[0],100*r[4]))
print('news mean %.2f  share >=0.5: %d/%d | others mean %.2f  share >=0.5: %d/%d'%(np.mean([r[4] for r in hit]),sum(r[4]>=.5 for r in hit),len(hit),np.mean([r[4] for r in ctl]),sum(r[4]>=.5 for r in ctl),len(ctl)))
print('others predicted >=0.5:',[(r[1],round(r[0]),round(r[4],2)) for r in ctl if r[4]>=.5])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(9,9)); e=(T.c,T.c+W*T.a,T.f+H*T.e,T.f); ax.imshow(Z,extent=e,cmap='Greys_r',vmin=470,vmax=560); m=np.ma.masked_less(P,.1); ax.imshow(m,extent=e,cmap='Blues',vmin=0,vmax=1,alpha=.75)
ax.plot([g[1] for g in G]+[G[0][1]],[g[0] for g in G]+[G[0][0]],'k-',lw=2)
for r in rows:
    ax.plot(r[3],r[2],'o',color='red' if r[5] else 'orange',ms=7 if r[5] else 3); 
    if r[5]: ax.text(r[3]+.0008,r[2],r[1],color='red',fontsize=9,weight='bold')
ax.set_xlim(78.455,78.525); ax.set_ylim(17.305,17.372); ax.set_aspect(1.047); ax.set_title('Gurram Cheruvu: predicted path of water leaving the dam (blue)\nRed: places named in news of the Oct 2020 breach. Orange: other places. Black: HMDA line',fontsize=10); fig.savefig(HERE+'flow.png',dpi=95,bbox_inches='tight')
