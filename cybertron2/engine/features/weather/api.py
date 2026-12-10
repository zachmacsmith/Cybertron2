"""The weather's public interface (DA-24, rule A): every name code outside engine/features/weather/ may use.

- **the day's environment** (environment.py): a cold night at a place, the spell, the weather at a place and its values, wet, snow lying, heavy rain lately,
  what a place lets the senses through (visibility, loudness, open air, the weather's share), a field's crop standing high, smoke,
  a fire under no roof in the night's weather (its fuel, whether it goes out),
  felled ground, the ground's going, the weather in words;
- **the weather scheduler** (climate.py, D4-109): whether a world has one (on), its parameters and state, a node's physical values a
  day (env), the region's, storms and a storm coming, a node's label, the senses' share, frost, a run's summary.

Where the two modules share a name (spell, place), the interface gives the day's environment's: it asks the scheduler itself.
"""
from __future__ import annotations

from cybertron2.engine.features.weather.climate import (  # noqa: F401  the weather scheduler
    env, frost, label, on, params, region, state, storm_coming, storms, summary, vis,
)
from cybertron2.engine.features.weather.environment import (  # noqa: F401  the day's environment
    WET, cold, crop_high, felled, fire_fuel, fire_out, ground_factor, loudness, open_air, place, scheduled, since_heavy_rain, smoky, snow_lying, spell, stock_context, values,
    visibility, weather, weather_lets, wet, words,
)
from cybertron2.engine.features.weather.place import (  # noqa: F401  the weather where one is, asked with the place view (DA-25 2a)
    cold_here, event_context, since_heavy_rain_here, snow_lying_here, values_here, weather_here, wet_here, words_here,
)
