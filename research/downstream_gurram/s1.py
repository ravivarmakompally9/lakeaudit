import requests,csv,numpy as np,rasterio,warnings; warnings.filterwarnings('ignore')
from rasterio.vrt import WarpedVRT; from rasterio.features import rasterize; from rasterio.transform import from_origin
from pystac_client import Client; from pyproj import Transformer; from scipy.ndimage import uniform_filter
from concurrent.futures import ThreadPoolExecutor
R=str(__import__('pathlib').Path(__file__).resolve().parents[2])+'/'; t=Transformer.from_crs(4326,32644,always_xy=True)
from shapely.geometry import Polygon
G=[t.transform(float(r['lon'])+6,float(r['lat'])) for r in csv.DictReader(open(R+'reference/hmda_ftl/vertices/4000.csv'))]; poly=Polygon(G); A=poly.area/4046.86
x0,y0,x1,y1=poly.buffer(300).bounds; x0,y1=np.floor(x0/10)*10,np.ceil(y1/10)*10; W,H=int((x1-x0)/10),int((y1-y0)/10); T=from_origin(x0,y1,10,10); M=rasterize([poly],(H,W),transform=T).astype(bool)
c=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1')
it=list(c.search(collections=['sentinel-1-rtc'],bbox=[78.483,17.311,78.494,17.321],datetime='2020-05-01/2021-01-31',max_items=200).items()); print('radar scenes',len(it))
tok=requests.get('https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-1-rtc',timeout=30); print('token',tok.status_code); tk=tok.json().get('token') if tok.ok else None
def f(i):
    try:
        u=i.assets['vv'].href+'?'+tk
        with rasterio.open(u) as s, WarpedVRT(s,crs='EPSG:32644',transform=T,width=W,height=H,resampling=rasterio.enums.Resampling.bilinear) as v: a=v.read(1).astype(float)
        a[a<=0]=np.nan; db=10*np.log10(uniform_filter(np.nan_to_num(a,nan=.1),3)); w=(db<-15)&M
        return str(i.datetime)[:16],i.properties.get('sat:relative_orbit'),i.properties.get('sat:orbit_state'),round(w.sum()*100/4046.86,1)
    except Exception as e: return str(i.datetime)[:16],'ERR',repr(e)[:90],None
if tk:
    with ThreadPoolExecutor(6) as ex: r=sorted(ex.map(f,it),key=lambda z:z[0])
    print('sheet area from points',round(A,1),'ac'); [print(*x, '' if x[3] is None else f'= {x[3]/90.69:.0%} of HMDA full area') for x in r]
