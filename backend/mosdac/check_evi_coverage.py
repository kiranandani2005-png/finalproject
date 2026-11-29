import glob
import os
import netCDF4

TARGET_LAT = 16.18
TARGET_LON = 74.82

files = glob.glob(
    r"downloads\E06OCM_L2C_LAC_EV\2026\*\*.nc"
)

print(f"Target: {TARGET_LAT}, {TARGET_LON}")
print("=" * 100)

for file_path in files:
    filename = os.path.basename(file_path)

    try:
        with netCDF4.Dataset(file_path, "r") as ds:
            lat = ds.variables["latitude"][:]
            lon = ds.variables["longitude"][:]

            lat_min = float(lat.min())
            lat_max = float(lat.max())
            lon_min = float(lon.min())
            lon_max = float(lon.max())

            covers = (
                lat_min <= TARGET_LAT <= lat_max
                and lon_min <= TARGET_LON <= lon_max
            )

            print(f"\nFILE: {filename}")
            print(f"Latitude : {lat_min:.4f} to {lat_max:.4f}")
            print(f"Longitude: {lon_min:.4f} to {lon_max:.4f}")
            print(f"COVERS TARGET: {covers}")

    except Exception as e:
        print(f"\nFILE: {filename}")
        print(f"STATUS: INVALID/CORRUPTED")
        print(f"ERROR: {e}")