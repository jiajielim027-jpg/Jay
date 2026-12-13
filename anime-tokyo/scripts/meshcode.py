"""Japanese standard grid square (地域メッシュ) helper.

Usage:
    python anime-tokyo/scripts/meshcode.py 35.6896 139.7006        # lat lon -> 3rd-level code + 3x3 neighbours
    python anime-tokyo/scripts/meshcode.py 53394526                 # code -> south-west corner, centre, bounds

3rd-level (3次メッシュ, about 1 km): 8 digits.
  digits 1-2: floor(lat * 1.5)        digits 3-4: floor(lon) - 100
  digit  5  : 1/8 of the 1st-level cell in lat (5' steps)
  digit  6  : 1/8 in lon (7.5' steps)
  digit  7  : 1/10 of that in lat (30" steps)
  digit  8  : 1/10 in lon (45" steps)
PLATEAU tiles its CityGML by these codes (file names start with the code),
so this tells you which files to download for a place.
"""
import sys

LAT1, LON1 = 2 / 3, 1.0            # 1st level: 40' x 1 deg
LAT2, LON2 = LAT1 / 8, LON1 / 8    # 2nd level: 5' x 7.5'
LAT3, LON3 = LAT2 / 10, LON2 / 10  # 3rd level: 30" x 45"


def to_code(lat, lon):
    p, a = divmod(lat, LAT1)
    q = int(lon) - 100
    b = lon - int(lon)
    r, c = divmod(a, LAT2)
    s, d = divmod(b, LON2)
    t = int(c / LAT3)
    u = int(d / LON3)
    return f"{int(p):02d}{q:02d}{int(r)}{int(s)}{t}{u}"


def to_bounds(code):
    code = str(code)
    if len(code) != 8 or not code.isdigit():
        raise ValueError("need an 8-digit 3rd-level mesh code")
    p, q = int(code[0:2]), int(code[2:4])
    r, s, t, u = (int(ch) for ch in code[4:8])
    lat0 = p * LAT1 + r * LAT2 + t * LAT3
    lon0 = q + 100 + s * LON2 + u * LON3
    return lat0, lon0, lat0 + LAT3, lon0 + LON3


def neighbours(code):
    lat0, lon0, lat1, lon1 = to_bounds(code)
    clat, clon = (lat0 + lat1) / 2, (lon0 + lon1) / 2
    rows = []
    for dy in (1, 0, -1):
        rows.append([to_code(clat + dy * LAT3, clon + dx * LON3) for dx in (-1, 0, 1)])
    return rows


def main(argv):
    if len(argv) == 2:
        lat, lon = float(argv[0]), float(argv[1])
        code = to_code(lat, lon)
        lat0, lon0, lat1, lon1 = to_bounds(code)
        print(f"point      : {lat:.6f}, {lon:.6f}")
        print(f"3rd-level  : {code}")
        print(f"cell       : S {lat0:.6f}  W {lon0:.6f}  N {lat1:.6f}  E {lon1:.6f}")
        print(f"position   : {(lat - lat0) / LAT3:.2f} up, {(lon - lon0) / LON3:.2f} across (0..1)")
        print("3x3 (north at top):")
        for row in neighbours(code):
            print("   " + "  ".join(row))
    elif len(argv) == 1:
        lat0, lon0, lat1, lon1 = to_bounds(argv[0])
        print(f"code   : {argv[0]}")
        print(f"south-west : {lat0:.6f}, {lon0:.6f}")
        print(f"centre     : {(lat0 + lat1) / 2:.6f}, {(lon0 + lon1) / 2:.6f}")
        print(f"north-east : {lat1:.6f}, {lon1:.6f}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
