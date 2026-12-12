"""Shared helpers for the Seine-to-Litani notebooks.

The same Sentinel-2 pre-processing (cloud masking, spectral indices) and the
same two study areas are used unchanged in all three notebooks. Every method is
run in both basins: checked in the Seine, where reference data exist, then
applied as is to the Bekaa / Litani.
"""
import os

import ee
import requests

# --- Sentinel-2 settings shared by all notebooks
CS_THRESHOLD = 0.60          # Cloud Score+ cs_cdf: keep pixels >= this (higher = stricter)
S2_BANDS = ["B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B11", "B12"]


def init_ee(project_id):
    """Connect to Earth Engine (opens a browser window the first time) and create output folders."""
    try:
        ee.Initialize(project=project_id)
    except Exception:
        ee.Authenticate()
        ee.Initialize(project=project_id)
    os.makedirs("figures", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)
    print("Earth Engine ready")


def worldcover():
    """ESA WorldCover 2021 v200, 10 m land-cover map (band 'Map')."""
    return ee.ImageCollection("ESA/WorldCover/v200").first().select("Map")


def regions():
    """The two study areas used in notebooks 01 and 03.

    Both hold a reservoir and the irrigated cropland around it, over a similar
    size (about 70-95 km across):
    - seine: Champagne humide + Champagne crayeuse, upstream of Paris on the
      Marne, Aube and Seine. It contains the Seine Grands Lacs reservoirs (Der,
      Orient, Amance, Temple), which sustain low flows in Paris, and the irrigated
      chalk plain; every withdrawal there is declared;
    - bekaa: the Bekaa Valley (Litani basin) inside Lebanon, with Lake Qaraoun.
    """
    lebanon = (ee.FeatureCollection("FAO/GAUL/2015/level0")
               .filter(ee.Filter.eq("ADM0_NAME", "Lebanon")).geometry())
    return {
        "seine": {"label": "Champagne (upper Seine basin, France)",
                  "bbox": [3.80, 48.15, 4.95, 49.00],          # lon_min, lat_min, lon_max, lat_max
                  "aoi": ee.Geometry.Rectangle([3.80, 48.15, 4.95, 49.00]),
                  "crs": "EPSG:2154"},                         # Lambert-93
        "bekaa": {"label": "Bekaa Valley (Litani basin, Lebanon)",
                  "bbox": [35.70, 33.55, 36.45, 34.35],
                  "aoi": ee.Geometry.Rectangle([35.70, 33.55, 36.45, 34.35])
                           .intersection(lebanon, ee.ErrorMargin(100)),
                  "crs": "EPSG:32636"},                        # UTM 36N
    }


def landcover_asset(project_id, key):
    """Earth Engine asset where notebook 01 saves the land-cover map of a region (read by notebook 03)."""
    return f"projects/{project_id}/assets/landcover_2025_{key}"


def s2_collection(region, start, end, max_scene_cloud=70):
    """Sentinel-2 L2A surface reflectance, cloud-masked with Cloud Score+, scaled to 0-1."""
    cs_plus = ee.ImageCollection("GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED")
    col = (ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
           .filterBounds(region)
           .filterDate(start, end)
           .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", max_scene_cloud))
           .linkCollection(cs_plus, ["cs_cdf"]))

    def mask(img):
        clear = img.select("cs_cdf").gte(CS_THRESHOLD)
        scaled = img.updateMask(clear).select(S2_BANDS).divide(10000)
        # Arithmetic (divide) drops the image's metadata, including its acquisition date:
        # copy it back, otherwise a later .filterDate() on the collection finds no images.
        return scaled.copyProperties(img, img.propertyNames())

    return col.map(mask)


def add_indices(img):
    """Add NDVI (vegetation), NDWI and MNDWI (water) and NDBI (built-up) bands."""
    ndvi  = img.normalizedDifference(["B8", "B4"]).rename("NDVI")
    ndwi  = img.normalizedDifference(["B3", "B8"]).rename("NDWI")
    mndwi = img.normalizedDifference(["B3", "B11"]).rename("MNDWI")
    ndbi  = img.normalizedDifference(["B11", "B8"]).rename("NDBI")
    return img.addBands([ndvi, ndwi, mndwi, ndbi])


def ndmi(img):
    """NDMI (normalised difference moisture index, NIR vs SWIR): high when the canopy is well watered."""
    return img.normalizedDifference(["B8", "B11"]).rename("NDMI")


def save_thumb(image, vis, path, region, dims=1400):
    """Save a PNG preview of an image over a region.

    vis = visualisation parameters, or None/{} if the image is already an RGB visualisation.
    """
    img = image.visualize(**vis) if vis else image
    url = img.getThumbURL({"region": region, "dimensions": dims, "format": "png"})
    r = requests.get(url, timeout=300)
    if not r.ok:
        # Earth Engine puts the real reason (e.g. timeout, memory limit) in the response body
        print("Earth Engine said:", r.text[:500])
    r.raise_for_status()
    with open(path, "wb") as f:
        f.write(r.content)
    print("saved", path)
