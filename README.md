# From Seine to Litani: monitoring land cover and reservoir water with Sentinel-2

**Develop and validate in a basin with plenty of data, transfer to a data-poor one.**
Three Sentinel-2 methods (land cover, reservoir water, irrigated cropland) run **in both basins with the same code and thresholds**. In the upper Seine basin (France) reference data are published, so each method is checked or calibrated there. It is then applied unchanged to the Bekaa Valley and the Litani river (Lebanon), where irrigation dominates water use and public monitoring data are scarce.

Everything runs in Google Earth Engine through the Python API: three notebooks share one Sentinel-2 pre-processing module (`s2tools.py`).

![Location of the two study areas](figures/location_map.png)

*The two study areas have the same make-up, a reservoir and the irrigated cropland around it (about 70–95 km across): Champagne, upstream of Paris, with the Seine Grands Lacs reservoirs that sustain low flows in Paris; and the Bekaa Valley with Lake Qaraoun on the Litani.*

## Key results
- **Land cover, 10 m, 6 SEEA/LCCS classes:** area-weighted agreement with ESA WorldCover **84 % ± 2 %** in Champagne and **83 % ± 2 %** in the Bekaa. Cropland is mapped well in Champagne (user's accuracy 96 %), less so in the Bekaa (60 %).
- **Reservoirs, monthly 2017–2025:** the large Seine reservoirs reach the same full surface every year. Qaraoun does not: its yearly peak ranges from 10.8 km² (2019, 2024) down to 5.5 km² (2025). This is consistent with the [water-quantity indicators](https://www.litani.gov.lb/en-US/indicators/indicatorswaterquantity) published by the Litani River Authority.
- **Irrigation, calibrated in Champagne:** the NDMI rule places irrigation where withdrawals are declared (Spearman **0.72** across ~7 × 6 km cells, vs 0.69 for an NDVI-only rule). It does **not** track year-to-year volumes: the mapped area is largest in the wettest summers.
- **Irrigation, transferred to the Bekaa:** 41–75 km² of irrigated summer crops per year (6–11 % of flat cropland). The smallest area (2025) coincides with the lowest spring storage in Qaraoun.

## What the notebooks do
| Notebook | Seine (check) | Bekaa / Litani (transfer) | Output |
|---|---|---|---|
| [`01_landcover`](01_landcover.ipynb) | Champagne humide + crayeuse | Bekaa Valley | 10 m land-cover maps 2025, accuracy assessment in both |
| [`02_reservoirs_water`](02_reservoirs_water.ipynb) | 4 Seine Grands Lacs reservoirs | Lake Qaraoun | Monthly water surface 2017–2025, seasonal filling cycles |
| [`03_irrigation`](03_irrigation.ipynb) | Champagne, calibrated on declared withdrawals | Bekaa Valley, same thresholds | Irrigated cropland per year; Bekaa compared with Qaraoun storage |

The three steps form a chain: 01's cropland class is the mask for 03, and 03 reads Qaraoun storage from 02. The study areas and the shared code (Earth Engine connection, Cloud Score+ masking, spectral indices, previews) are set once in `s2tools.py`.

## Results

### 1. Land cover 2025
<p align="center">
  <img src="figures/landcover_map_seine.png" width="40%" alt="Land cover, Champagne">
  <img src="figures/landcover_map_bekaa.png" width="40%" alt="Land cover, Bekaa">
  <br><img src="figures/legend.png" width="60%" alt="Legend">
</p>

| | Champagne | Bekaa |
|---|---|---|
| Overall agreement, area-weighted (95 % CI) | 84.2 % ± 2.3 | 83.4 % ± 2.3 |
| Kappa | 0.55 | 0.44 |
| Validation points | 900 | 900 |

User's / producer's accuracy by class (agreement with WorldCover):

| Class | Champagne UA | Champagne PA | Bekaa UA | Bekaa PA |
|---|---|---|---|---|
| Tree-covered areas | 0.96 | 0.87 | 0.86 | 0.84 |
| Grassland and shrub-covered | 0.44 | 0.64 | 0.97 | 0.85 |
| Herbaceous crops | 0.96 | 0.86 | 0.60 | 0.76 |
| Artificial surfaces | 0.34 | 0.83 | 0.42 | 0.87 |
| Inland water bodies | 0.86 | 0.88 | 0.31 | 0.97 |
| Herbaceous wetland | 0.17 | 0.92 | 0.05 | 0.85 |

The dominant class of each region is mapped well (crops in Champagne, grassland and shrub in the Bekaa), which keeps the area-weighted figure high. Rare classes are over-mapped: user's accuracy is low for artificial surfaces and wetland in both regions, and for water in the Bekaa. In the Bekaa, 46 of the 150 points mapped as crops are grassland/shrub in WorldCover. Area estimates corrected for these errors (Olofsson et al., 2014): herbaceous crops **5 081 ± 177 km²** in Champagne (mapped 4 572) and **567 ± 91 km²** in the Bekaa (mapped 714). Full tables: `outputs/accuracy_by_class_<region>.csv`, `outputs/confusion_matrix_<region>.csv`.

### 2. Reservoir water surface 2017–2025
![Seasonal cycle](figures/reservoir_seasonal_cycle.png)

The Seine reservoirs follow their operating rule: they fill in winter, the three large ones are full from March to July (≥ 96 % of the maximum surface on average; Pannecière 79–91 %) and are drawn down from August to support summer low flows, reaching their minimum in November. The three large ones come back to the same full surface every year (Der-Chantecoq 41.6–42.0 km², Orient 25.0–25.3 km²). Qaraoun is never full on average (peak 81 % in June) and its yearly peak varies widely: 10.3–10.8 km² in 2019, 2020, 2022 and 2024, 6.5 km² in 2018, and 5.5 km² in 2025, the lowest of the series. Monthly series per lake: [`figures/reservoir_water_2017_2025.png`](figures/reservoir_water_2017_2025.png), `outputs/reservoir_water_monthly.csv`.

### 3. Irrigated cropland
**Seine check.** The NDMI threshold kept is **0.15**: mean Spearman correlation between mapped irrigated area and declared withdrawals per cell is **0.72** over 2019–2024 (from 0.69 to 0.74 by year), against 0.69 with the NDVI-only rule. Adding the water-stress test helps most in 2019 (0.60 → 0.71). Across years, however, the mapped area and the declared volume move in **opposite directions** (r = −0.97, n = 6): the two wettest summers (2021 and 2024, July–August P − PET of −115 and −194 mm, against about −450 mm in the dry years) have the largest mapped area (1 305 and 1 375 km²) and the smallest withdrawals (18 and 17 Mm³). In wet summers rainfed crops are not stressed and pass the rule. The map locates irrigation, but its yearly total is not a measure of irrigation.

<p align="center">
  <img src="figures/seine_irrigation_vs_withdrawals.png" width="45%" alt="Champagne: irrigated area vs withdrawals per cell">
  <img src="figures/irrigated_bekaa_2025.png" width="45%" alt="Bekaa: irrigated cropland 2025 (green) on Sentinel-2">
</p>

**Bekaa transfer.** With the same thresholds, irrigated summer crops cover 41–75 km² per year, 6–11 % of the 666 km² of flat cropland; the NDVI-only rule would give 3–4 times more (164–237 km²). Summers in the Bekaa are equally dry every year (P − PET −442 to −472 mm), so the wet-summer problem seen in Champagne does not arise there. The area is largest in 2019 (75 km²) and smallest in 2025 (41 km²), the year Qaraoun's spring surface (the larger of April and May) was also the lowest (5.4 km², against 8.5–10.8 km² in other years). Over the seven years the rank correlation between the two is 0.57: 2025 is the clearest match, and seven years are too few to say more.

![Irrigated area vs Qaraoun](figures/bekaa_irrigated_vs_qaraoun.png)

## Method
**A. Land cover.** Median Sentinel-2 composites for spring (Apr–Jun) and summer (Jul–Sep) 2025, so that crop stages are separated. 30 predictors: 10 bands plus NDVI, NDWI, MNDWI and NDBI for each season, plus elevation and slope. Random Forest with 200 trees, 600 stratified training samples per class, labels from WorldCover mapped to six SEEA land-cover classes (based on FAO LCCS): trees (WorldCover 10), grassland and shrub (20, 30), herbaceous crops (40), artificial (50), water (80), herbaceous wetland (90). Accuracy: a separate sample stratified by map class (150 points per class), confusion matrix, user's and producer's accuracy, kappa, area-weighted accuracy and area estimates with 95 % CIs (Olofsson et al., 2014).

**B. Reservoirs.** Monthly cloud-masked composites; water = MNDWI > 0 inside the JRC maximum water extent; months with less than 90 % cloud-free lake area are dropped (6 of 525). Relative filling = surface ÷ maximum observed, to compare lakes of different size.

**C. Irrigated cropland.** A pixel of the *herbaceous crops* class (map A, slope < 5°) is irrigated when it carries a summer crop (90th percentile of NDVI, July–September, ≥ 0.40) **and** that crop is not water-stressed in the driest weeks (median NDMI, 15 July–31 August, ≥ threshold). The threshold is chosen in Champagne as the one whose map best matches declared withdrawals (BNPE) over a grid of ~7 × 6 km cells (Spearman correlation), then used unchanged in the Bekaa.

## Data
| Data | Earth Engine ID / source | Use |
|---|---|---|
| Sentinel-2 L2A surface reflectance | `COPERNICUS/S2_SR_HARMONIZED` | All composites |
| Cloud Score+ | `GOOGLE/CLOUD_SCORE_PLUS/V1/S2_HARMONIZED` | Cloud and shadow masking (cs_cdf ≥ 0.6) |
| ESA WorldCover 2021 v200 | `ESA/WorldCover/v200` | Training and reference labels |
| SRTM 30 m | `USGS/SRTMGL1_003` | Elevation and slope |
| JRC Global Surface Water 1.4 | `JRC/GSW1_4/GlobalSurfaceWater` | Maximum water extent of the reservoirs |
| FAO GAUL 2015 | `FAO/GAUL/2015/level0` | Lebanon boundary |
| ERA5-Land monthly | `ECMWF/ERA5_LAND/MONTHLY_AGGR` | Summer water balance (precipitation − potential evaporation) |
| BNPE water withdrawals | [Hub'Eau API](https://hubeau.eaufrance.fr/page/api-prelevements-eau) | Declared irrigation withdrawals, Seine calibration |

## Limitations
- Land-cover accuracy is **agreement with WorldCover 2021** (a map with its own errors, four years older than the imagery), not true accuracy, in both regions. Training and validation points come from the same reference map, so a few may coincide.
- Rare classes (wetland, artificial surfaces, water in the Bekaa) have low user's accuracy and wide confidence intervals. Bekaa cropland is partly confused with grassland/shrub, and that mask feeds the irrigation map.
- Reservoir surfaces are a proxy for volume; converting needs each lake's surface–volume curve. The JRC maximum extent is close to the published surface for Der-Chantecoq (43 vs ~48 km²), Orient (26 vs ~23) and Qaraoun (11 vs ~12), but well below it for Amance + Temple (9 vs ~23) and Pannecière (2.4 vs ~5): those two boxes need checking. A few isolated near-zero months for Qaraoun (April 2017, May 2019, March 2025) are probably masking artefacts. The 6 dropped months are all in November–February, so the filling phase has gaps.
- Irrigation in the Seine is checked against **declared withdrawal volumes**, not mapped irrigated fields: volume per cell depends on crops and weather as well as area, and a borehole may serve fields in the next cell. The threshold is chosen and scored on the same cells and years, so the Spearman value is optimistic; a leave-one-year-out check would be fairer.
- The NDMI threshold is **weakly constrained**: the mean Spearman correlation is 0.72 for every threshold from 0.05 to 0.20 (0.71 at 0.25 and 0.30), so the Seine data barely separate them, yet the irrigated area mapped in the Bekaa depends on that choice. A table of Bekaa areas for each candidate threshold would show how much.
- In Champagne the mapped totals are **not plausible as irrigated area**: dividing the declared volume by the mapped area gives only 13–40 mm of water per year (`outputs/irrigated_area_seine.csv`), which suggests the rule counts far more land as irrigated than is actually watered there.
- The Bekaa irrigation map has **no ground truth** and uses thresholds calibrated in another climate. Orchards and vineyards (mapped as trees) are left out, and the 2025 cropland mask is used for every year. Seven years are too few to link irrigated area to Qaraoun storage.

## Next steps
- Water **consumption** in the Bekaa from FAO WaPOR evapotranspiration.
- In the Seine: check reservoir surfaces against Seine Grands Lacs published levels, and the irrigation map against crop parcels (RPG register).
- Check validation points by eye on very high resolution imagery; run the same pipeline in SEPAL.

## References
- Olofsson, P., Foody, G. M., Herold, M., Stehman, S. V., Woodcock, C. E., & Wulder, M. A. (2014). Good practices for estimating area and assessing accuracy of land change. *Remote Sensing of Environment*, 148, 42–57.
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200.
- Pekel, J.-F. et al. (2016). High-resolution mapping of global surface water and its long-term changes. *Nature*, 540, 418–422.
