if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

"""Check public EODC GFM classifications at fixed Lidlington station-area offsets."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen
from collections import Counter
from pyproj import Transformer
import rasterio as rio
from open_asset import open_asset
from rasterio.windows import Window

query='https://stac.eodc.eu/api/v1/search?'+urlencode(dict(collections='GFM',
    bbox='-0.56,52.00,-0.54,52.05',datetime='2024-09-23T23:00:00Z/2024-09-29T23:00:00Z',limit=100))
p=Path(sys.argv[1])
if not p.exists():
    with urlopen(query,timeout=40) as f: p.write_bytes(f.read())
raw=p.read_bytes()
stac=json.loads(raw)
assert not any(i['rel']=='next' for i in stac['links'])
lat,lon=52.04153646314,-0.55892831899
source_dates=['2024-09-24T06:15:08Z','2024-09-27T17:50:10Z','2024-09-29T06:23:28Z']
x,y=Transformer.from_crs(4326,27700,always_xy=True).transform(lon,lat)
source_pts=[(i,j,x+i,y+j) for i in range(-60,61,20) for j in range(-60,61,20)]
kinds=('exclusion_mask','ensemble_flood_extent','ensemble_water_extent','advisory_flags')
out={'station_ATCO':'9100LDLNGTN','station_lat_lon':[lat,lon],
  'catalogue_query':query,'catalogue_sha256':hashlib.sha256(raw).hexdigest(),
  'all_bbox_hits':len(stac['features']),'passes':[]}
with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'):
 for time in source_dates:
    select=[i for i in stac['features'] if i['properties']['datetime']==time and i['properties']['Equi7Tile']=='EU020M_E039N021T3']
    assert len(select)==1
    i=select[0]
    properties=i['properties']
    res={'id':i['id'],'sensing':time,'processing':properties['processing:datetime'],'created':properties['created'],
         'archive_processing_version':properties['processing:version'],'assets':{},'offset_samples':[]}
    a={}
    for kind in kinds:
        url=i['assets'][kind]['href']
        assert url.startswith('https://data.eodc.eu/')
        with open_asset(url) as f:
            assert f.dtypes[0]=='uint8' and f.nodata==255 and f.res==(20,20)
            tf=Transformer.from_crs(27700,f.crs,always_xy=True)
            idx=[f.index(*tf.transform(e,n)) for _,_,e,n in source_pts]
            rs,cs=map(min,zip(*idx)); re,ce=map(max,zip(*idx))
            mat=f.read(1,window=Window(cs,rs,ce-cs+1,re-rs+1))
            if kind==kinds[0]: old_idx=idx; old_grid=(f.crs,f.transform,f.shape)
            else: assert idx==old_idx and old_grid==(f.crs,f.transform,f.shape)
            a[kind]=[int(mat[r-rs,c-cs]) for r,c in idx]
            res['assets'][kind]={'href':url,'window_sha256':hashlib.sha256(mat.tobytes()).hexdigest(),
                'values':dict(Counter(a[kind])),'range_rows_cols':[rs,re,cs,ce]}
    res['unique_sample_cells']=len(set(old_idx))
    for j,(e,n,_,_) in enumerate(source_pts):
        vals={k:a[k][j] for k in kinds}
        assert vals['exclusion_mask'] in (0,1,255)
        res['offset_samples'].append(dict(east_m=e,north_m=n,**vals))
    def mins(t,u): return (datetime.fromisoformat(t)-datetime.fromisoformat(u)).total_seconds()/60
    res['processing_minus_sensing_minutes']=mins(res['processing'],time)
    res['created_minus_sensing_minutes']=mins(res['created'],time)
    out['passes'].append(res)
print(json.dumps(out,indent=2))
