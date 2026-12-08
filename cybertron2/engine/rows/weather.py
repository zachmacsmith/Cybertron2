"""The environment: weather by spell, the climate, and its terms (moved from data.py, build plan 1.4)."""

# ---------------------------------------------------------------------------------------------------- the environment (37.2's spec)
# The day's weather by spell (environment/scheduler.md, D2-69, D2-99; calibrate): the chances of each kind of day within a spell.
# A spell comes from the world's spec (`spells`: [{kind, from, to}], days counted from 1); otherwise `normal`. Rain falls as snow in
# winter and on cold days. Each kind's effect on the senses (environment/visibility.md, D2-99) and whether it wets what lies out.
WEATHER = {
    "clear": {"sight": 1.0, "sound": 1.0, "wet": False, "words": "a clear day"},
    "rain": {"sight": 0.8, "sound": 0.7, "wet": True, "words": "rain all day"},
    "heavy rain": {"sight": 0.6, "sound": 0.5, "wet": True, "words": "heavy rain, the ground running with water"},
    "fog": {"sight": 0.3, "sound": 1.0, "wet": False, "words": "a thick fog lying on the land"},
    "snow": {"sight": 0.5, "sound": 0.7, "wet": True, "words": "snow falling"},
    "gale": {"sight": 0.9, "sound": 0.5, "wet": False, "words": "a gale tearing at the roofs", "loud": "loud"},
}

SPELLS = {
    "normal": {"clear": 0.55, "rain": 0.25, "heavy rain": 0.05, "fog": 0.10, "gale": 0.05},
    "wet": {"clear": 0.20, "rain": 0.45, "heavy rain": 0.20, "fog": 0.15},
    "dry": {"clear": 0.85, "rain": 0.03, "fog": 0.07, "gale": 0.05},
    "cold snap": {"clear": 0.50, "fog": 0.15, "snow": 0.30, "gale": 0.05},
    "storm": {"clear": 0.05, "rain": 0.25, "heavy rain": 0.40, "gale": 0.30},
}

# The weather scheduler (D4-109; engine/climate.py; proposals/weather_scheduler.md). A world with a `climate:` block draws its
# weather here; one without keeps the hand-written spells. Temperate lowland first values (calibrate), on the day clock.
CLIMATE = {
    # the seasons' means at a node at height 0: temperature (°C), the chance a day is wet, a wet day's rain (mm)
    "temp": {"spring": 9.0, "summer": 16.0, "autumn": 11.0, "winter": 4.0},
    "temp_sd": 2.5,                  # the day's spread about its type's mean
    "diurnal": {"clear": 6.0, "cloud": 3.0},    # how far the night falls below the day's mean: a clear night, a cloudy one
    "wet_p": {"spring": 0.45, "summer": 0.40, "autumn": 0.55, "winter": 0.55},
    "rain_mm": 4.5, "heavy_mm": 12.0,
    "wind": 5.0, "gale": 17.0, "gust": 0.45,   # m/s: a day's mean wind; a gale at or above; the wind field's spread
    "snow_below": 1.5,               # rain falls as snow at or below this temperature (or a little above it after a hard frost)
    "fog_p": {"spring": 0.15, "summer": 0.03, "autumn": 0.30, "winter": 0.30},   # a settled, still day: fog in the low ground
    "height_m": [20, 90, 200, 400],  # a parcel's height rank (0 to 3) as metres
    "lapse": 0.0065,                 # °C a metre
    "orographic": 0.0015,            # rain's chance x (1 + this x metres)
    "corr_km": 100.0,                # how far apart places stop sharing weather (e-folding distance)
    "km_a_day": 25.0,                # a day's travel on a road, as distance
    "persist": {"temp": 0.7, "rain": 0.3, "wind": 0.5},   # day-to-day persistence of each local field (AR(1))
    "year_sd": {"temp": 0.6, "wet": 0.12}, "year_persist": 0.4,   # a year's anomaly, and how much of it carries to the next
    # daily weather types (after Lamb's British types): how often (base), how long they hold, what they do to the day
    "types": {
        "settled":   {"base": 0.30, "hold": 0.75, "temp": {"summer": 2.0, "winter": -2.0}, "rain": 0.2, "wind": 0.5, "clear": True},
        "westerly":  {"base": 0.30, "hold": 0.60, "temp": {"summer": -0.5, "winter": 1.0}, "rain": 1.5, "wind": 1.2},
        "cyclonic":  {"base": 0.18, "hold": 0.55, "temp": {}, "rain": 2.1, "wind": 1.5},
        "northerly": {"base": 0.09, "hold": 0.50, "temp": {"spring": -3.0, "summer": -3.0, "autumn": -3.0, "winter": -3.5}, "rain": 0.8,
                      "wind": 1.3, "clear": True},
        "easterly":  {"base": 0.09, "hold": 0.60, "temp": {"summer": 1.5, "winter": -3.5}, "rain": 0.5, "wind": 1.0, "clear": True},
        "storm":     {"base": 0.05, "hold": 0.35, "temp": {}, "rain": 2.4, "wind": 2.0},
    },
    # moving storms: born upwind on stormy days, crossing the region on a track, adding wind and rain where they pass (D4-110)
    "storms": {"p": {"storm": 0.7, "cyclonic": 0.15, "westerly": 0.04}, "heading": 0.0, "heading_sd": 0.6,   # radians, 0 = toward the east
               "speed": [150.0, 400.0], "radius": [30.0, 80.0], "wind": [8.0, 16.0], "rain": 1.0},  # km a day, km, m/s added at the centre
    # eras: regimes of the climate over years (weather only: disease and ecology are other systems, D4-109)
    "eras": {
        "steady": {"temp": 0.0, "wet": 0.0, "spread": 1.0, "types": {}, "years": 20, "next": {"dry": 0.3, "wet": 0.3, "cold": 0.2, "warm": 0.2}},
        "warm":   {"temp": 0.5, "wet": 0.0, "spread": 1.0, "types": {"settled": 1.2}, "years": 25, "next": {"steady": 0.6, "dry": 0.4}},
        "cold":   {"temp": -0.7, "wet": 0.05, "spread": 1.3, "types": {"northerly": 1.6, "easterly": 1.4, "storm": 1.3}, "years": 30,
                   "next": {"steady": 0.6, "wet": 0.4}},
        "wet":    {"temp": 0.0, "wet": 0.13, "spread": 1.0, "types": {"cyclonic": 1.2, "westerly": 1.15, "settled": 0.85}, "years": 6,
                   "next": {"steady": 1.0}},
        "dry":    {"temp": 0.3, "wet": -0.15, "spread": 1.3, "types": {"settled": 1.35, "easterly": 1.2, "cyclonic": 0.8, "westerly": 0.85}, "years": 6,
                   "next": {"steady": 0.7, "warm": 0.3}},
        "stormy": {"temp": 0.0, "wet": 0.0, "spread": 1.0, "types": {"storm": 2.2, "cyclonic": 1.15, "settled": 0.9}, "years": 5, "next": {"steady": 1.0}},
    },
    # how much the day lets the senses through, from its values (D4-111): rain, falling snow and fog dim sight; wind and rain mask sound
    "vis": {"sight": {"rain_per_mm": 0.035, "rain_max": 0.5, "snow": 0.5, "fog": 0.3},
            "sound": {"wind_from": 4.0, "wind_per_ms": 0.03, "wind_max": 0.6, "rain_per_mm": 0.025, "rain_max": 0.3}},
    "shocks": {"dark year": {"p": 0.007, "temp": -1.5, "wet": 0.15, "years": [1, 2]}},     # a volcanic winter: rare, short
}

ENV = {
    "night": {"sight": 0.1, "moon": 0.25, "sound": 1.2},            # D2-99: light only for night events
    "snow_melt": 3,                                                 # snow lies until three days without frost
    "snow_ground": 0.5,                                             # things on the ground under lying snow
    "crop_high": 0.5,                                               # a grain crop standing high: that field's sight
    "crop_high_from": 0.6,                                          # ... from this share of its growing time until reaped
    "smoke": 0.7,                                                   # a parcel with smoke that day
    "felled": {"below": 0.3, "sight": 0.8},                         # a wood felled below this share of its timber is open ground
    "smoke_tags": ["smithing"], "smoke_techs": ["charcoal", "smelt", "dry meat", "dry fish", "smoke fish", "smoke meat", "tend the smoke", "boil salt"],
    "mask": {"very": 0.3, "loud": 0.6},                             # D2-100: quieter sounds near something very loud, or loud
    "loud_kinds": {"fight": "very", "raid": "very", "threat": "very"},
    "loud_tags": {"smithing": "loud"}, "loud_techs": {"mill": "loud", "water mill": "loud", "grind": "loud"},
    "inside_sound": 0.5,                                            # walls
    "ford_high_after": 2,                                           # a ford is high for 2 days after heavy rain (world/roads.md)
}
