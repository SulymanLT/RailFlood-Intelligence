if not __debug__:
    raise RuntimeError("Run without -O so data integrity checks remain active.")

"""Live fixed-radius GFM sensitivity, using baseline acquisition receipt metadata."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from pyproj import Transformer
import rasterio as rio
from open_asset import open_asset
from rasterio.windows import Window


def classify(mask, flood, water):
    if mask == 255:
        return 'mask_nodata'
    if mask == 1:
        return 'excluded'
    if mask != 0:
        raise ValueError(f'Unknown exclusion code: {mask}')
    if 255 in (flood, water):
        return 'class_nodata'
    if flood not in (0, 1) or water not in (0, 1):
        raise ValueError(f'Unknown classification codes: {flood}/{water}')
    return 'classifiable'


def check(receipt):
    lat, lon = receipt['station_lat_lon']
    x, y = Transformer.from_crs(4326, 27700, always_xy=True).transform(lon, lat)
    layers = ('exclusion_mask', 'ensemble_flood_extent', 'ensemble_water_extent', 'advisory_flags')
    out = []
    with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR'):
        for scene in receipt['passes']:
            samples, hashes = {}, {}
            grid = None
            for layer in layers:
                url = scene['assets'][layer]['href']
                if not url.startswith('https://data.eodc.eu/'):
                    raise ValueError('Unexpected source')
                with open_asset(url) as f:
                    assert f.dtypes[0]=='uint8' and f.nodata==255 and f.res==(20,20)
                    key = f.crs, f.transform, f.shape
                    if grid is None:
                        grid = key
                        tf = Transformer.from_crs(27700, f.crs, always_xy=True)
                        row, col = f.index(*tf.transform(x, y))
                        window = Window(col-25, row-25, 51, 51)
                        assert col>=25 and row>=25 and col+25<f.width and row+25<f.height
                        rr, cc = np.indices((51, 51))
                        xx,yy = f.xy(rr.ravel()+row-25, cc.ravel()+col-25)
                        ee,nn = Transformer.from_crs(f.crs,27700,always_xy=True).transform(xx,yy)
                        distance = np.hypot(np.asarray(ee)-x, np.asarray(nn)-y).reshape((51,51))
                        assert np.min(distance[[0,-1],:]) > 240 and np.min(distance[:,[0,-1]]) > 240
                    else:
                        assert key == grid
                    vals = f.read(1, window=window)
                    hashes[layer] = hashlib.sha256(vals.tobytes()).hexdigest()
                    samples[layer] = vals.ravel()
            status=np.array([classify(*vals) for vals in zip(*(samples[k] for k in layers[:3]))])
            rows=[]
            for radius in (60,120,240):
                inside=distance.ravel()<=radius
                eligible=inside & (status=='classifiable')
                row={'radius_m':radius,'cells':int(inside.sum())}
                row.update({s:int((inside & (status==s)).sum()) for s in ('excluded','mask_nodata','class_nodata','classifiable')})
                assert sum(row[s] for s in ('excluded','mask_nodata','class_nodata','classifiable'))==row['cells']
                row.update({k:int(((samples[k]==1)&eligible).sum()) for k in layers[1:3]})
                advisory=samples['advisory_flags']
                row['nonzero_advisory']=int((eligible & (advisory>0)&(advisory<255)).sum())
                row['advisory_nodata']=int((eligible & (advisory==255)).sum())
                rows.append(row)
            out.append(dict(sensing=scene['sensing'], tile_id=scene['id'], hashes=hashes, rows=rows))
    return out


if __name__ == '__main__':
    print(json.dumps(check(json.loads(Path(sys.argv[1]).read_text())), indent=2))
