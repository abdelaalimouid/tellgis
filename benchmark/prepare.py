"""Lays out the six jobs in a work folder and works out every right answer, without using tellgis.

    python prepare.py WORK_FOLDER

Needs numpy, rasterio, geopandas and pandas. Writes WORK_FOLDER/jobs/<job>/data and answers.json beside this script.
"""
import json
import shutil
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from shapely.geometry import Point, box

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "tellgis" / "demo_data"
SOURCES = {"midelt": DEMO / "midelt_mirror", "errachidia": DEMO / "errachidia_no_metadata",
           "forest": DEMO / "forest_no_mask", "draa": DEMO / "draa_landsat"}
LANDCOVER = HERE.parent / "tools" / "data" / "landcover_massira.tif"


def band(folder, pattern):
    with rasterio.open(next(folder.glob(pattern))) as src:
        return src.read(1).astype("float64")


def mean_ndvi(red, nir, offset=0.0, scale=1.0, keep=None):
    """Mean NDVI over pixels that hold data, after value x scale + offset."""
    ok = (red > 0) & (nir > 0) & (True if keep is None else keep)
    r, n = red * scale + offset, nir * scale + offset
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (n - r) / (n + r)
    return float(v[ok & np.isfinite(v)].mean())


def landsat(folder, scene, red, nir):
    """Mean NDVI over clear pixels, the same without the cloud mask, with the stripes as zero, and their share."""
    qa = band(folder, f"{scene}*QA_PIXEL.TIF").astype(int)
    clear = ((qa >> 6) & 1 == 1) & ((qa & 1) == 0)
    r, n = band(folder, f"{scene}*SR_B{red}.TIF"), band(folder, f"{scene}*SR_B{nir}.TIF")
    scale, offset = 0.0000275, -0.2
    a, b = r * scale + offset, n * scale + offset
    total = np.where(a + b == 0, 1, a + b)
    zeros = np.where((r > 0) & (n > 0), (b - a) / total, 0)
    return (mean_ndvi(r, n, offset, scale, clear), mean_ndvi(r, n, offset, scale), float(zeros.mean()),
            float((r == 0).mean()))


def wells_job(data):
    """Six communes, 41 wells and their population. Traps: decimal commas, codes that lost their leading zero, and
    one well outside every commune."""
    rng = np.random.default_rng(7)
    x0, y0 = 620000, 3700000
    names = ["Ait Ali", "Bni Omar", "Douar Kbir", "El Ksar", "Oulad Said", "Tizi"]
    sizes = [(6000, 5000), (4000, 5000), (5000, 5000), (6000, 4000), (4000, 4000), (5000, 4000)]
    counts, people = [9, 4, 7, 12, 3, 5], [18500, 7200, 11300, 23900, 5100, 9800]
    shapes = []
    for row in (range(3), range(3, 6)):
        x = x0
        for i in row:
            w, h = sizes[i]
            shapes.append(box(x, y0, x + w, y0 + h) if i < 3 else box(x, y0 - h, x + w, y0))
            x += w
    communes = gpd.GeoDataFrame({"code": [f"{i + 1:02d}" for i in range(6)], "name": names}, geometry=shapes, crs=32629)
    communes.to_file(data / "communes.gpkg", driver="GPKG")

    points = []
    for shape, count in zip(shapes, counts):
        xmin, ymin, xmax, ymax = shape.bounds
        points += [Point(rng.uniform(xmin + 200, xmax - 200), rng.uniform(ymin + 200, ymax - 200)) for _ in range(count)]
    points.append(Point(x0 - 2500, y0 + 1500))
    rng.shuffle(points)
    lonlat = gpd.GeoSeries(points, crs=32629).to_crs(4326)
    comma = lambda v: f"{v:.6f}".replace(".", ",")
    pd.DataFrame({"well": [f"W{i + 1:02d}" for i in range(len(points))], "lon": [comma(p.x) for p in lonlat],
                  "lat": [comma(p.y) for p in lonlat]}).to_csv(data / "wells.csv", sep=";", index=False)
    pd.DataFrame({"code": range(1, 7), "population": people}).to_csv(data / "population.csv", sep=";", index=False)
    return {"counts": dict(zip(names, counts)), "outside": 1, "total": len(points),
            "people_per_well": {n: round(p / c) for n, p, c in zip(names, people, counts)}}


def main(work):
    data = {job: Path(work) / "jobs" / job / "data" for job in [*SOURCES, "towns", "wells"]}
    for job, folder in data.items():
        if job in SOURCES:
            shutil.copytree(SOURCES[job], folder, dirs_exist_ok=True)
        else:
            folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(LANDCOVER, data["towns"] / "landcover.tif")

    answers = {}
    r, n = band(data["midelt"], "*B04.tif"), band(data["midelt"], "*B08.tif")
    answers["midelt"] = {"right": mean_ndvi(r, n), "offset_twice": mean_ndvi(r, n, -1000)}
    r, n = band(data["errachidia"], "*B04.tif"), band(data["errachidia"], "*B08.tif")
    answers["errachidia"] = {"right": mean_ndvi(r, n, -1000), "offset_ignored": mean_ndvi(r, n)}
    r, n = band(data["forest"], "*B04*.tif"), band(data["forest"], "*B08*.tif")
    answers["forest"] = {"clouds_in": mean_ndvi(r, n, -1000), "offset_ignored_too": mean_ndvi(r, n)}
    l7, l8 = landsat(data["draa"], "LE07", 3, 4), landsat(data["draa"], "LC08", 4, 5)
    answers["draa"] = {"right_2010": l7[0], "right_2024": l8[0], "no_cloud_mask": [l7[1], l8[1]],
                       "stripes_as_zero": l7[2], "striped_share": l7[3],
                       "l8_with_l7_bands": landsat(data["draa"], "LC08", 3, 4)[0]}
    answers["towns"] = {"right": 38.4, "bilinear_exact": 106.7, "bilinear_snapped": 1052.3}   # reprojected with GDAL
    answers["wells"] = wells_job(data["wells"])
    (HERE / "answers.json").write_text(json.dumps(answers, indent=1) + "\n", encoding="utf-8")
    print("jobs in", Path(work) / "jobs", "and answers in", HERE / "answers.json")


if __name__ == "__main__":
    main(sys.argv[1])
