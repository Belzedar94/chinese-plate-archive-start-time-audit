# Programs that fetched and prepared the data

These are the working programs as they ran on 28 December 2026. They are here for reading and not for the check: `verify_offline.py` does not start them. They need a network, about 100 GB of transfer and paths of one computer (`D:/hunter_scratch/...`, `RUN_05/` stands for the log folder). The checked programs are in `code/`.

| Folder | What it does |
|---|---|
| `1_star_lists` | reads the star list of each plate as a stream, measures the squeeze of the field, the year from star motions and the colour term, and writes `data/plates.csv`, `squeeze.csv`, `star_years.csv`, `star_colours.csv`, `star_lists/` |
| `2_published_positions` | takes the lines of the Chinese stations from the files of the Minor Planet Center (numbered asteroids up to 32,560, comets, unnumbered ones), integrates orbits back to 1953 with DE440, matches lines and plates, asks JPL Horizons (drawn lines, and all comets of Qingdao and Xinglong) |
| `3_asteroids_on_scans` | draws the plates, fetches scans, finds spots that are no stars, places of the asteroids, the blind search. `sample9.py`, `get9.py`, `go9.py`, `sources3.py`, `trail_pack.py` belong to the tests of amendment 9, `strips.py` and `merge_strips.py` cut the pixels along the paths for amendment 10 |
| `4_envelopes` | draws envelopes, makes sheets without the archive's values, writes down the readings |
| `5_pulsating_stars` | RR Lyrae stars from Gaia DR3 and their points in the photometric release |
| `6_gate` | live search for earlier reports |
