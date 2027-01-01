"""The files a run's own page reads (c2viz/site/society), made for any published run: tables arranged by day, of which a browser fetches the part
it shows (docs/cybertron2/proposals/site_run_files.md).

    python -m c2viz.site.run_tables RUN... [--cache DIR] [--out DIR] [--push]     read from the dataset, built here; up only with --push

A run being published gets them by itself (__main__.after_publish).

    <out>/runs/<run>/site/core.json      the run as its page opens: people, days, events, food
                         more.json       what each view needs once: counts of things held, ground, household rules
                         head.json       the map's world
                         *.parquet       replies, messages, thinking, senses, holdings (ten days together), minds (a person together), map (a day)
                         index.json      where each of those groups lies, so a part is one request
                         feet.bin        every table's footer together, which saves a request a table
"""
