def upsert_position(cursor, data, heading, rot):
    cursor.execute(
        """
        INSERT INTO vessel_positions (
            mmsi, latitude, longitude, speed, course,
            heading, rot, navigational_status, last_seen
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
        ON CONFLICT (mmsi) DO UPDATE SET
            latitude            = EXCLUDED.latitude,
            longitude           = EXCLUDED.longitude,
            speed               = EXCLUDED.speed,
            course              = EXCLUDED.course,
            heading             = EXCLUDED.heading,
            rot                 = EXCLUDED.rot,
            navigational_status = EXCLUDED.navigational_status,
            last_seen           = NOW()
        """,
        (
            data.get("mmsi"),
            data.get("lat"),
            data.get("lon"),
            data.get("speed"),
            data.get("course"),
            heading,
            rot,
            str(data.get("status")),
        ),
    )


def append_track(cursor, data, heading, rot):
    cursor.execute(
        """
        INSERT INTO vessel_track (
            mmsi, latitude, longitude, speed, course,
            heading, rot, navigational_status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            data.get("mmsi"),
            data.get("lat"),
            data.get("lon"),
            data.get("speed"),
            data.get("course"),
            heading,
            rot,
            str(data.get("status")),
        ),
    )


def upsert_static_vessel(cursor, data):
    cursor.execute(
        """
        INSERT INTO vessels (
            mmsi, vessel_name, call_sign, ship_type,
            to_bow, to_stern, to_port, to_starboard,
            destination, last_updated
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        ON CONFLICT (mmsi) DO UPDATE SET
            vessel_name  = EXCLUDED.vessel_name,
            call_sign    = EXCLUDED.call_sign,
            ship_type    = EXCLUDED.ship_type,
            to_bow       = EXCLUDED.to_bow,
            to_stern     = EXCLUDED.to_stern,
            to_port      = EXCLUDED.to_port,
            to_starboard = EXCLUDED.to_starboard,
            destination  = EXCLUDED.destination,
            last_updated = NOW()
        """,
        (
            data.get("mmsi"),
            data.get("shipname"),
            data.get("callsign"),
            str(data.get("ship_type")),
            data.get("to_bow"),
            data.get("to_stern"),
            data.get("to_port"),
            data.get("to_starboard"),
            data.get("destination"),
        ),
    )


def upsert_aton(cursor, data, name, lat, lon):
    cursor.execute(
        """
        INSERT INTO atons (
            mmsi, name, aid_type, latitude, longitude, location, last_seen_at
        )
        VALUES (%s, %s, %s, %s, %s,
                ST_SetSRID(ST_MakePoint(%s, %s), 4326)::geography,
                NOW())
        ON CONFLICT (mmsi) DO UPDATE
        SET
            name = EXCLUDED.name,
            aid_type = EXCLUDED.aid_type,
            latitude = EXCLUDED.latitude,
            longitude = EXCLUDED.longitude,
            location = EXCLUDED.location,
            last_seen_at = NOW()
        """,
        (
            data.get("mmsi"),
            name,
            data.get("aid_type"),
            lat,
            lon,
            lon,
            lat,
        ),
    )


def upsert_methydro(cursor, parsed, mmsi):
    cursor.execute(
        """
        INSERT INTO aton_methydro (
            mmsi, latitude, longitude, observed_at,
            wind_avg_kn, wind_gust_kn, wind_dir_deg, gust_dir_deg,
            air_temp_c, humidity_pct, dew_point_c,
            pressure_hpa, pressure_trend,
            visibility_nm,
            water_level_cm, water_level_trend,
            current_speed_kn, current_dir_deg,
            last_updated
        )
        VALUES (
            %s, %s, %s,
            CASE
                WHEN %s IS NOT NULL AND %s IS NOT NULL AND %s IS NOT NULL
                THEN date_trunc('month', NOW())
                     + (%s - 1) * INTERVAL '1 day'
                     + %s * INTERVAL '1 hour'
                     + %s * INTERVAL '1 minute'
                ELSE NOW()
            END,
            %s, %s, %s, %s,
            %s, %s, %s,
            %s, %s,
            %s,
            %s, %s,
            %s, %s,
            NOW()
        )
        ON CONFLICT (mmsi) DO UPDATE SET
            latitude         = EXCLUDED.latitude,
            longitude        = EXCLUDED.longitude,
            observed_at      = EXCLUDED.observed_at,
            wind_avg_kn      = EXCLUDED.wind_avg_kn,
            wind_gust_kn     = EXCLUDED.wind_gust_kn,
            wind_dir_deg     = EXCLUDED.wind_dir_deg,
            gust_dir_deg     = EXCLUDED.gust_dir_deg,
            air_temp_c       = EXCLUDED.air_temp_c,
            humidity_pct     = EXCLUDED.humidity_pct,
            dew_point_c      = EXCLUDED.dew_point_c,
            pressure_hpa     = EXCLUDED.pressure_hpa,
            pressure_trend   = EXCLUDED.pressure_trend,
            visibility_nm    = EXCLUDED.visibility_nm,
            water_level_cm   = EXCLUDED.water_level_cm,
            water_level_trend= EXCLUDED.water_level_trend,
            current_speed_kn = EXCLUDED.current_speed_kn,
            current_dir_deg  = EXCLUDED.current_dir_deg,
            last_updated     = NOW()
        """,
        (
            mmsi,
            parsed["lat"],
            parsed["lon"],
            parsed["day"], parsed["hour"], parsed["minute"],
            parsed["day"], parsed["hour"], parsed["minute"],
            parsed["wind_avg_kn"], parsed["wind_gust_kn"],
            parsed["wind_dir_deg"], None,
            parsed["air_temp_c"], parsed["humidity_pct"], parsed["dew_point_c"],
            parsed["pressure_hpa"], parsed["pressure_trend"],
            parsed["visibility_nm"],
            parsed["water_level_cm"], parsed["water_level_trend"],
            parsed["current_speed_kn"], parsed["current_dir_deg"],
        ),
    )
