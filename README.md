# Can a satellite flood map resolve conditions at Lidlington station?

**On all three acquisition dates, the exclusion mask covered all 456 sampled cells within 240 m. These scenes cannot establish whether the track was dry or flooded.**

![Lidlington | Excluded cells per acquisition, September 2024](comparison.svg)

[Summary table](summary.csv) · [Check the calculations](check.py) · [Research portfolio](https://github.com/SulymanLT/flood-infrastructure-research)

The 60, 120 and 240 m circles contained 29, 115 and 456 unique native cell centres per acquisition. All were excluded on 24, 27 and 29 September 2024. The circles overlap. Summing the three counts would count the same locations repeatedly. The raster windows were read from the public EODC archive with TLS verification enabled.

## Check the result

Run `python check.py` with Python 3.10 or later to check the summary checksum and table structure and redraw the figure without network access. After the full workflow below, run the following from the repository root to compare your new results with those aggregates.

```sh
python3 gfm/spatial_check.py out/receipt-live.json > out/spatial-live.json
python3 check.py out/spatial-live.json
```

## Methods and reproduction

With Python 3.12, Bash and network access:

    python3 -m pip install -r requirements.txt
    bash gfm/replay_public.sh out

No account, fixture, API key or private URL is required. The script fetches the public EODC STAC catalogue for the fixed September 2024 event window, reads 12 small numeric raster windows remotely, and writes catalogue-live.json, receipt-live.json and station-table.md locally. The receipt records catalogue SHA-256 plus window digests. Keep outputs outside the source tree. The public response can change; source version, tile, grid and thematic coding must be checked before comparing historical digests. This edition only contains the Lidlington GFM workflow; it does not promise replay of Ahr/Vesdre, NASA OPERA, or broader railway analyses.

The verified reference run sampled 49 offsets (48 distinct native grid cells per date) in each of three scenes. Every sampled point was excluded under the product mask; water/flood zero codes on those points are not dry labels. The experiment concerns station vicinity, not a surveyed rail alignment. Sensing times, product processing and archive item creation are not confirmed public availability or operator receipt. No historic delivery, incident detection accuracy or reopening suitability is verified. See the [protocol](gfm/RailFlood_Lidlington_GFM_Protocol.md).

Credit modified Copernicus Sentinel data (2024) and the Copernicus Emergency Management Service Global Flood Monitoring product under the [provider terms](https://global-flood.emergency.copernicus.eu/terms-of-service/). Station reference is Department for Transport [NaPTAN](https://www.data.gov.uk/dataset/ff93ffc1-6656-47d8-9155-85ea0b8f2251/naptan), UK Open Government Licence. Incident timing uses [Network Rail’s closure](https://www.networkrailmediacentre.co.uk/news/railway-engineers-respond-to-flooding-on-the-marston-vale-line) and [reopening notices](https://www.networkrailmediacentre.co.uk/news/railway-engineers-reopen-the-marston-vale-line-after); no photos are reproduced. No third-party assets are redistributed.

## Fixed-radius spatial sensitivity

After the main replay, run `python3 gfm/spatial_check.py out/receipt-live.json > out/spatial-live.json`. This independently reads expanded live windows and counts unique native cell centres in 60/120/240 m circles, not offset points. Code meanings follow [JRC Table 10](https://publications.jrc.ec.europa.eu/repository/bitstream/JRC131351/JRC131351_01.pdf#page=19). The masks take precedence even where classification values are zero or nodata. The nine explicit thematic cases are tested with `python3 -B gfm/test_spatial.py`. See the [fixed protocol](gfm/spatial_protocol.md).

When using an HTTPS proxy whose trusted organisational CA is in the system bundle but not in the Python wheel's bundle, set `CURL_CA_BUNDLE` to the local path of the trusted PEM bundle (for example `/etc/ssl/certs/ca-certificates.crt` on Debian-derived systems). Keep certificate verification enabled.

If GDAL's bundled HTTPS client cannot use the machine's trusted roots but system curl verifies the same host, run both commands with `GFM_FULL_OBJECT=1`. This portability mode uses current curl (at least 7.84 for response headers) with TLS verification on, downloads one complete public raster at a time to a temporary directory, and deletes each raster after extracting the same small window. It transfers more bytes and rejects partial HTTP responses. No credentials or insecure SSL options are used.

## Attribution

Sulyman Lukman Oluwatoyin · Department of Railway Engineering, University of Abuja · [ORCID](https://orcid.org/0009-0009-7205-2823)

Research pilot, December 2026. Cite the repository URL and commit used. Original code is shared for inspection with no additional reuse license granted. Source providers retain their rights. The summary contains aggregate research results only.
