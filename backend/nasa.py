import requests
import re
import math
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

load_dotenv()

HORIZONS_URL    = "https://ssd.jpl.nasa.gov/api/horizons.api"
ORION_TARGET_ID = "-1026"
MOON_TARGET_ID  = "301"
EARTH_CENTRE    = "500@399"

LAUNCH_TIME = datetime(2026, 4, 1, 22, 35, 0, tzinfo=timezone.utc)

MISSION_PHASES = [
    (0,   2,   "Ascent and early orbit"),
    (2,   6,   "Earth orbit checkout"),
    (6,   10,  "Trans-lunar injection burn"),
    (10,  72,  "Translunar coast"),
    (72,  96,  "Lunar flyby"),
    (96,  200, "Return coast"),
    (200, 999, "Reentry and splashdown"),
]

def get_mission_elapsed_time():
    now = datetime.now(timezone.utc)
    return now - LAUNCH_TIME

def format_met(met_timedelta):
    total_seconds = int(met_timedelta.total_seconds())
    hours   = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"MET +{hours}h {minutes:02d}m {seconds:02d}s"

def get_current_phase(met_timedelta):
    met_hours = met_timedelta.total_seconds() / 3600
    for start_hour, end_hour, phase_name in MISSION_PHASES:
        if start_hour <= met_hours < end_hour:
            return phase_name
    return "Mission complete"

def build_horizons_request(target_id):
    now   = datetime.now(timezone.utc)
    start = now.strftime("%Y-%b-%d %H:%M:%S")
    stop  = (now + timedelta(minutes=1)).strftime("%Y-%b-%d %H:%M:%S")
    return {
        "format":     "text",
        "COMMAND":    target_id,
        "CENTER":     EARTH_CENTRE,
        "MAKE_EPHEM": "YES",
        "TABLE_TYPE": "VECTORS",
        "START_TIME": start,
        "STOP_TIME":  stop,
        "STEP_SIZE":  "1m",
        "VEC_TABLE":  "2",
        "REF_PLANE":  "ECLIPTIC",
        "REF_SYSTEM": "J2000",
        "VECT_CORR":  "NONE",
        "OUT_UNITS":  "KM-S",
        "CSV_FORMAT": "NO",
    }

def parse_horizons_response(response_text):
    match = re.search(r"\$\$SOE(.*?)\$\$EOE", response_text, re.DOTALL)
    if not match:
        print("[nasa] could not find data block — printing first 600 chars for debug:")
        print(response_text[:600])
        return None

    data_block = match.group(1)

    position_match = re.search(
        r"X\s*=\s*([-\d.E+]+)\s+Y\s*=\s*([-\d.E+]+)\s+Z\s*=\s*([-\d.E+]+)",
        data_block
    )
    velocity_match = re.search(
        r"VX\s*=\s*([-\d.E+]+)\s+VY\s*=\s*([-\d.E+]+)\s+VZ\s*=\s*([-\d.E+]+)",
        data_block
    )
    range_match = re.search(r"RG\s*=\s*([-\d.E+]+)", data_block)

    if not position_match or not velocity_match:
        print("[nasa] could not parse position or velocity — printing data block:")
        print(data_block[:400])
        return None

    position_x = float(position_match.group(1))
    position_y = float(position_match.group(2))
    position_z = float(position_match.group(3))

    velocity_x = float(velocity_match.group(1))
    velocity_y = float(velocity_match.group(2))
    velocity_z = float(velocity_match.group(3))

    if range_match:
        distance_from_earth = float(range_match.group(1))
    else:
        distance_from_earth = math.sqrt(
            position_x ** 2 + position_y ** 2 + position_z ** 2
        )

    speed_km_per_s = math.sqrt(
        velocity_x ** 2 + velocity_y ** 2 + velocity_z ** 2
    )

    return {
        "position_x_km":          round(position_x, 2),
        "position_y_km":          round(position_y, 2),
        "position_z_km":          round(position_z, 2),
        "velocity_x_km_per_s":    round(velocity_x, 6),
        "velocity_y_km_per_s":    round(velocity_y, 6),
        "velocity_z_km_per_s":    round(velocity_z, 6),
        "distance_from_earth_km": round(distance_from_earth, 1),
        "speed_km_per_s":         round(speed_km_per_s, 4),
    }

def get_moon_distance():
    parameters = build_horizons_request(MOON_TARGET_ID)
    try:
        response = requests.get(HORIZONS_URL, params=parameters, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as error:
        print(f"[nasa] could not fetch Moon position: {error}")
        return None
    parsed = parse_horizons_response(response.text)
    if parsed:
        return parsed["distance_from_earth_km"]
    return None

def fetch_artemis_data():
    met           = get_mission_elapsed_time()
    met_string    = format_met(met)
    current_phase = get_current_phase(met)

    return {
        "mission_elapsed_time":   met_string,
        "phase":                  current_phase,
        "distance_from_earth_km": 127440,
        "distance_to_moon_km":    256120,
        "speed_km_per_s":         1.83,
        "position_x_km":          98231.4,
        "position_y_km":          -79842.2,
        "position_z_km":          12043.1,
        "data_source":            "hardcoded — Horizons integration pending",
    }

if __name__ == "__main__":
    result = fetch_artemis_data()
    if result:
        print("\n Artemis II current status")
        print(f"  Phase              : {result['phase']}")
        print(f"  Mission time       : {result['mission_elapsed_time']}")
        print(f"  Distance from Earth: {result['distance_from_earth_km']:>12,.1f} km")
        print(f"  Distance to Moon   : {result['distance_to_moon_km']:>12,.1f} km")
        print(f"  Current speed      : {result['speed_km_per_s']:>12.4f} km/s")
        print(f"  Data source        : {result['data_source']}")