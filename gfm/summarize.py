import json,sys
from pathlib import Path
r=json.loads(Path(sys.argv[1]).read_text())
print('| Sensing (UTC) | Sampled offsets | Unique grid cells | Excluded points | Eligible points |')
print('| --- | ---: | ---: | ---: | ---: |')
for p in r['passes']:
 s=p['offset_samples']; valid=lambda x: all(x[k]!=255 for k in ('exclusion_mask','ensemble_water_extent','ensemble_flood_extent'))
 excluded=sum(valid(x) and x['exclusion_mask']==1 for x in s)
 eligible=sum(valid(x) and x['exclusion_mask']==0 for x in s)
 print(f"| {p['sensing']} | {len(s)} | {p['unique_sample_cells']} | {excluded} | {eligible} |")
