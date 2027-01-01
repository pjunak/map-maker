# Checking elevation readouts on the globe

The globe previously reported the nearest planet node even when a province
or local window covered it. The [inspection rule](../../adr/0103-regional-detail-on-the-globe.md)
now selects a fully visible regional map. The flat map and the globe use the
same pixel centre, elevation and lake mask for that map. The readout names
the level so a transition to a coarser map is visible.

## Repeat check on Aethelara

We reopened the existing 3.2-million-node [relief v70](../relief/2026-12-15-plains.md)
parent at 93.53° W, 14.96° S. Each window had 512 pixels per side. The
SHA-256 of each elevation array matched the corresponding earlier run.

| Window | Radius | Pixel width | Matching readouts | Elevation at the central sample |
|---|---:|---:|---:|---:|
| Region | 300 km | 1,172 m | 749 / 749 | 169 m |
| Province | 25 km | 98 m | 749 / 749 | 168 m |
| Local | 5 km | 20 m | 749 / 749 | 172 m |

To repeat, use one worker and the same parent and tile settings as in the
plains check. Take every sixteenth row and column starting at zero. Keep pixel
centres inside 96% of the radius. Convert each to longitude and latitude
with `window_lonlat`. With a 4,096-pixel world map, a 1,600 by 1,000 globe
view centred on the window and 16× zoom, check that each sample meets
`drapes_in_full_at`. Map it back through `Drape.interior_position` and compare
the pixel and `region_readout` with the original. The central sample in the
table is the pixel immediately southeast of the centre.

This checks projection and sampling at one location. The elevations at
different scales can differ. The Tk drill-down test in `test_planet_ui.py`
checks which map wins when two are open. Synthetic tests in `test_map_views.py`
cover the date line, poles, edge fade and a foreshortened globe.
