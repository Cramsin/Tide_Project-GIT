import logging

from . import storage
from .decoders import clean_heading, clean_name, clean_rot, parse_methydro_bits

log = logging.getLogger(__name__)


def handle_position(cursor, data):
    heading = clean_heading(data.get("heading"))
    rot = clean_rot(data.get("rot"))
    storage.upsert_position(cursor, data, heading, rot)
    storage.append_track(cursor, data, heading, rot)


def handle_static(cursor, data):
    storage.upsert_static_vessel(cursor, data)
    log.info(
        "STATIC → MMSI=%s NAME=%s TYPE=%s",
        data.get("mmsi"),
        data.get("shipname"),
        data.get("ship_type"),
    )


def handle_aton(cursor, data):
    mmsi = data.get("mmsi")
    name = clean_name(data.get("name"))
    lat = data.get("y") or data.get("lat")
    lon = data.get("x") or data.get("lon")

    if lat is None or lon is None:
        log.debug("Skipping AtoN %s - no valid position", mmsi)
        return
    if lat == 0 and lon == 0:
        log.debug("Skipping AtoN %s - zero position", mmsi)
        return

    storage.upsert_aton(cursor, data, name, lat, lon)
    log.debug("AtoN stored MMSI=%s name=%s", mmsi, name)


def handle_methydro(cursor, data):
    dac = data.get("dac")
    fid = data.get("fid")

    if dac != 1 or fid != 31:
        return

    mmsi = data.get("mmsi")
    raw = data.get("data", b"")
    if len(raw) < 20:
        log.warning("Type 8 MMSI=%s payload too short (%s bytes)", mmsi, len(raw))
        return

    try:
        parsed = parse_methydro_bits(raw)
    except Exception as exc:
        log.error("Type 8 MMSI=%s decode failed: %s", mmsi, exc)
        return

    log.info(
        "METHYDRO → MMSI=%s lat=%s lon=%s wind=%s tide=%s",
        mmsi,
        parsed["lat"],
        parsed["lon"],
        parsed.get("wind_avg_kn"),
        parsed.get("water_level_cm"),
    )
    storage.upsert_methydro(cursor, parsed, mmsi)
