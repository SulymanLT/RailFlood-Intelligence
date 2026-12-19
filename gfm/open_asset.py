"""Raster reader with an optional TLS-verified full-object portability mode."""
from contextlib import contextmanager
import os
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path
import rasterio as rio

@contextmanager
def open_asset(url):
    if not url.startswith('https://data.eodc.eu/'):
        raise ValueError('Unexpected EODC asset URL')
    if os.getenv('GFM_FULL_OBJECT') != '1':
        with rio.open('/vsicurl/'+url) as dataset:
            yield dataset
        return
    with TemporaryDirectory() as tmp:
        tif = Path(tmp)/'asset.tif'
        meta=subprocess.check_output(['curl','--fail','--silent','--show-error',
            '--retry','3','--max-time','120','--proto','=https','-o',str(tif),
            '-w','%{http_code}\t%header{content-range}',url],text=True)
        if meta != '200\t':
            raise ValueError(f'Expected a complete 200 raster, got {meta}')
        with rio.open(tif) as dataset:
            yield dataset
