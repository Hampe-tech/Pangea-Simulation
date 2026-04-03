import pygplates
import json

# Load the rotation model files (adjust paths to where you downloaded them)
rotation_model = pygplates.RotationModel("GeoData/FeatureCollections/Rotations/Zahirovic_etal_2022_OptimisedMantleRef_and_NNRMantleRef.rot")
static_polygons = pygplates.FeatureCollection("GeoData/FeatureCollections/StaticPolygons/Global_EarthByte_GPlates_PresentDay_StaticPlatePolygons.gpmlz")

partitioner = pygplates.PlatePartitioner(static_polygons, rotation_model, reconstruction_time=0)

# Pre-reconstruct static polygons to present day for nearest-plate fallback
reconstructed_static_polygons = []
pygplates.reconstruct(static_polygons, rotation_model, reconstructed_static_polygons, reconstruction_time=0)

RECONSTRUCTION_TIME = 200  # Ma

cities = [
    # AFRICA
    {"city": "Lagos", "country": "Nigeria", "lat": 6.52, "lon": 3.38},
    {"city": "Cairo", "country": "Egypt", "lat": 30.04, "lon": 31.24},
    {"city": "Cape Town", "country": "South Africa", "lat": -33.93, "lon": 18.42},
    {"city": "Nairobi", "country": "Kenya", "lat": -1.29, "lon": 36.82},

    # SOUTH AMERICA
    {"city": "São Paulo", "country": "Brazil", "lat": -23.55, "lon": -46.63},
    {"city": "Buenos Aires", "country": "Argentina", "lat": -34.60, "lon": -58.38},
    {"city": "Lima", "country": "Peru", "lat": -12.05, "lon": -77.04},
    {"city": "Bogotá", "country": "Colombia", "lat": 4.71, "lon": -74.07},

    # NORTH AMERICA
    {"city": "New York", "country": "USA", "lat": 40.71, "lon": -74.01},
    {"city": "Los Angeles", "country": "USA", "lat": 34.05, "lon": -118.24},
    {"city": "Mexico City", "country": "Mexico", "lat": 19.43, "lon": -99.13},
    {"city": "Toronto", "country": "Canada", "lat": 43.65, "lon": -79.38},

    # EUROPE
    {"city": "London", "country": "UK", "lat": 51.51, "lon": -0.13},
    {"city": "Paris", "country": "France", "lat": 48.86, "lon": 2.35},
    {"city": "Stockholm", "country": "Sweden", "lat": 59.33, "lon": 18.07},
    {"city": "Rome", "country": "Italy", "lat": 41.90, "lon": 12.50},
    {"city": "Moscow", "country": "Russia", "lat": 55.76, "lon": 37.62},

    # EAST ASIA
    {"city": "Tokyo", "country": "Japan", "lat": 35.68, "lon": 139.69},
    {"city": "Beijing", "country": "China", "lat": 39.90, "lon": 116.40},
    {"city": "Seoul", "country": "South Korea", "lat": 37.57, "lon": 126.98},

    # SOUTH/SOUTHEAST ASIA
    {"city": "Mumbai", "country": "India", "lat": 19.08, "lon": 72.88},
    {"city": "Delhi", "country": "India", "lat": 28.61, "lon": 77.21},
    {"city": "Bangkok", "country": "Thailand", "lat": 13.76, "lon": 100.50},
    {"city": "Singapore", "country": "Singapore", "lat": 1.35, "lon": 103.82},

    # OCEANIA
    {"city": "Sydney", "country": "Australia", "lat": -33.87, "lon": 151.21},
    {"city": "Melbourne", "country": "Australia", "lat": -37.81, "lon": 144.96},
    {"city": "Auckland", "country": "New Zealand", "lat": -36.85, "lon": 174.76},

    # MIDDLE EAST
    {"city": "Dubai", "country": "UAE", "lat": 25.20, "lon": 55.27},
    {"city": "Istanbul", "country": "Turkey", "lat": 41.01, "lon": 28.98},

    # BONUS
    {"city": "Reykjavik", "country": "Iceland", "lat": 64.15, "lon": -21.94},
]

results = []

for c in cities:
    point = pygplates.PointOnSphere(c["lat"], c["lon"])

    # Use the partitioner to find which plate the point belongs to
    partition_result = partitioner.partition_point(point)

    if partition_result is None:
        # Fallback: find nearest polygon when point falls in a gap
        min_distance = float("inf")
        nearest_feature = None
        for reconstructed_poly in reconstructed_static_polygons:
            distance = pygplates.GeometryOnSphere.distance(
                point, reconstructed_poly.get_reconstructed_geometry()
            )
            if distance < min_distance:
                min_distance = distance
                nearest_feature = reconstructed_poly.get_feature()
        if nearest_feature is None:
            print(f"WARNING: {c['city']} not on any plate, skipping")
            continue
        partition_result = nearest_feature
        print(f"INFO: {c['city']} snapped to nearest plate (gap={min_distance:.4f} rad)")

    feature = partition_result.get_feature() if hasattr(partition_result, 'get_feature') else partition_result
    plate_id = feature.get_reconstruction_plate_id()
    rotation = rotation_model.get_rotation(RECONSTRUCTION_TIME, plate_id)
    reconstructed = rotation * point
    rlat, rlon = reconstructed.to_lat_lon()

    results.append({
        "city": c["city"],
        "country": c["country"],
        "plate_id": plate_id,
        "modern": {"lat": c["lat"], "lon": c["lon"]},
        "pangea": {"lat": round(rlat, 2), "lon": round(rlon, 2)},
    })
    print(f"{c['city']:20s}  ({c['lat']:7.2f}, {c['lon']:8.2f})  →  ({rlat:7.2f}, {rlon:8.2f})")

with open("pangea_cities.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"\nDone — {len(results)} cities written to pangea_cities.json")

