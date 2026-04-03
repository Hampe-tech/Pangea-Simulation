# Pangea Simulation

Reconstructs the paleogeographic positions of modern cities at 200 Ma (Early Jurassic / Pangea era) using [pyGPlates](https://www.gplates.org/docs/pygplates/).

## How it works

Each city coordinate is assigned to a tectonic plate via the GPlates static polygon dataset. The plate's rotation at 200 Ma is then applied to the present-day point to compute where that location sat during Pangea.

## Setup

**1. Install pyGPlates**

```bash
conda create -n pangea python=3.10
conda activate pangea
conda install -c conda-forge pygplates
```

**2. Download GeoData**

Download the GPlates sample data from [gplates.org](https://www.gplates.org) → Download → Sample Data, and place the extracted folder at `GeoData/` in the repo root.

The script uses:
- `GeoData/FeatureCollections/Rotations/Zahirovic_etal_2022_OptimisedMantleRef_and_NNRMantleRef.rot`
- `GeoData/FeatureCollections/StaticPolygons/Global_EarthByte_GPlates_PresentDay_StaticPlatePolygons.gpmlz`

**3. Run**

```bash
python simulator.py
```

Output is written to `pangea_cities.json`.

## Output format

```json
[
  {
    "city": "Lagos",
    "country": "Nigeria",
    "plate_id": 701,
    "modern": { "lat": 6.52, "lon": 3.38 },
    "pangea": { "lat": 12.34, "lon": -25.67 }
  }
]
```
