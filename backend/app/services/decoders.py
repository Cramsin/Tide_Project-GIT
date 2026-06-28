from bitstring import BitArray

HEADING_NOT_AVAILABLE = 511
ROT_NOT_AVAILABLE = -128


def clean_name(name: str) -> str:
    """Remove AIS padding characters and whitespace."""
    return (name or "").replace("@", "").strip()


def clean_heading(raw) -> float | None:
    """Convert AIS heading to degrees or None."""
    if raw is None:
        return None
    try:
        val = int(raw)
    except (ValueError, TypeError):
        return None
    return None if val == HEADING_NOT_AVAILABLE else float(val)


def clean_rot(raw) -> float | None:
    """Convert AIS rate-of-turn to degrees/minute or None."""
    if raw is None:
        return None
    try:
        val = float(raw)
    except (ValueError, TypeError):
        return None
    return None if val == ROT_NOT_AVAILABLE else val


def parse_methydro_bits(raw_bytes: bytes) -> dict:
    """Decode AIS Message 8, DAC=1, FI=31 (Met/Hydro)."""
    bits = BitArray(bytes=raw_bytes)

    def u(start, length):
        return bits[start:start + length].uint

    def s(start, length):
        return bits[start:start + length].int

    i = 0

    lon_raw = s(i, 25)
    i += 25
    lat_raw = s(i, 24)
    i += 24

    lon = lon_raw / 60_000.0
    lat = lat_raw / 60_000.0

    pos_acc = u(i, 1)
    i += 1

    day = u(i, 5)
    i += 5
    hour = u(i, 5)
    i += 5
    minute = u(i, 6)
    i += 6

    wind_avg = u(i, 7)
    i += 7
    wind_gust = u(i, 7)
    i += 7
    wind_dir = u(i, 9)
    i += 9
    gust_dir = u(i, 9)
    i += 9

    air_temp = s(i, 11)
    i += 11
    rel_hum = u(i, 7)
    i += 7
    dew_pt = s(i, 10)
    i += 10
    air_pres = u(i, 9)
    i += 9
    pres_tend = u(i, 2)
    i += 2

    vis_raw = u(i, 8)
    i += 8

    wl_raw = u(i, 12)
    i += 12
    wl_trend = u(i, 2)
    i += 2

    curr1_spd_raw = u(i, 8)
    i += 8
    curr1_dir = u(i, 9)
    i += 9

    curr2_spd_raw = u(i, 8)
    i += 8
    curr2_dir = u(i, 9)
    i += 9
    curr2_level = u(i, 5)
    i += 5

    curr3_spd_raw = u(i, 8)
    i += 8
    curr3_dir = u(i, 9)
    i += 9
    curr3_level = u(i, 5)
    i += 5

    sig_wave_h_raw = u(i, 8)
    i += 8
    wave_period = u(i, 6)
    i += 6
    wave_dir = u(i, 9)
    i += 9

    swell_h_raw = u(i, 8)
    i += 8
    swell_period = u(i, 6)
    i += 6
    swell_dir = u(i, 9)
    i += 9

    sea_state = u(i, 4)
    i += 4
    water_temp_raw = s(i, 10)
    i += 10
    precip = u(i, 3)
    i += 3
    salinity_raw = u(i, 9)
    i += 9
    ice = u(i, 2)
    i += 2
    _ = u(i, 10)

    def na(val, sentinel):
        return None if val == sentinel else val

    wind_avg_kn = na(wind_avg, 127)
    wind_gust_kn = na(wind_gust, 127)
    wind_dir_deg = None if wind_dir == 360 else wind_dir
    gust_dir_deg = None if gust_dir == 360 else gust_dir

    air_temp_c = None if air_temp == -1024 else air_temp / 10.0
    dew_point_c = None if dew_pt == 501 else dew_pt / 10.0
    humidity_pct = na(rel_hum, 101)

    if air_pres == 511:
        pressure_hpa = None
    elif air_pres == 0:
        pressure_hpa = 799
    elif 1 <= air_pres <= 401:
        pressure_hpa = 799 + air_pres
    elif air_pres == 402:
        pressure_hpa = 1201
    else:
        pressure_hpa = None

    pressure_trend = na(pres_tend, 3)

    if vis_raw == 127:
        visibility_nm = None
    else:
        visibility_nm = (vis_raw & 0x7F) / 10.0

    if wl_raw == 4001:
        water_level_cm = None
    else:
        water_level_cm = wl_raw - 1000

    water_level_trend = na(wl_trend, 3)

    current_speed_kn = None if curr1_spd_raw == 255 else curr1_spd_raw / 10.0
    current_dir_deg = None if curr1_dir == 360 else curr1_dir

    def decode_current(spd_raw, dir_raw):
        if spd_raw == 255:
            spd = None
        else:
            spd = spd_raw / 10.0
        direction = None if dir_raw == 360 else dir_raw
        return spd, direction

    current2_speed_kn, current2_dir_deg = decode_current(curr2_spd_raw, curr2_dir)
    current3_speed_kn, current3_dir_deg = decode_current(curr3_spd_raw, curr3_dir)

    def decode_height(raw):
        if raw == 255:
            return None
        return raw / 10.0

    sig_wave_height_m = decode_height(sig_wave_h_raw)
    swell_height_m = decode_height(swell_h_raw)

    def decode_period(raw):
        if raw == 63:
            return None
        if raw >= 61:
            return None
        return raw

    wave_period_s = decode_period(wave_period)
    swell_period_s = decode_period(swell_period)

    wave_dir_deg = None if wave_dir == 360 else wave_dir
    swell_dir_deg = None if swell_dir == 360 else swell_dir

    water_temp_c = None if water_temp_raw == 501 else water_temp_raw / 10.0
    salinity = None if salinity_raw >= 510 else salinity_raw / 10.0

    return {
        "lon": lon,
        "lat": lat,
        "day": na(day, 0),
        "hour": na(hour, 24),
        "minute": na(minute, 60),
        "wind_avg_kn": wind_avg_kn,
        "wind_gust_kn": wind_gust_kn,
        "wind_dir_deg": wind_dir_deg,
        "gust_dir_deg": gust_dir_deg,
        "air_temp_c": air_temp_c,
        "humidity_pct": humidity_pct,
        "dew_point_c": dew_point_c,
        "pressure_hpa": pressure_hpa,
        "pressure_trend": pressure_trend,
        "visibility_nm": visibility_nm,
        "water_level_cm": water_level_cm,
        "water_level_trend": water_level_trend,
        "current_speed_kn": current_speed_kn,
        "current_dir_deg": current_dir_deg,
        "pos_acc": pos_acc,
        "current2_speed_kn": current2_speed_kn,
        "current2_dir_deg": current2_dir_deg,
        "current2_level_m": None if curr2_level == 31 else curr2_level,
        "current3_speed_kn": current3_speed_kn,
        "current3_dir_deg": current3_dir_deg,
        "current3_level_m": None if curr3_level == 31 else curr3_level,
        "sig_wave_height_m": sig_wave_height_m,
        "wave_period_s": wave_period_s,
        "wave_dir_deg": wave_dir_deg,
        "swell_height_m": swell_height_m,
        "swell_period_s": swell_period_s,
        "swell_dir_deg": swell_dir_deg,
        "sea_state": sea_state,
        "water_temp_c": water_temp_c,
        "precip_type": precip,
        "salinity": salinity,
        "ice": ice,
    }
