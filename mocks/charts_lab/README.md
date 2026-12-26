# Charts lab

The Charts card on its own, drawn by the real page's code with real data: the
claude.ai artifact "Charts Lab" (docs/handoff.md, Group 38). Nothing here ships.

- `patch_app.py` the features, as edits to `app/forecast.html`; each must match
  exactly once. This is what gets ported.
- `patch_explore.py` the exploration features on top of it, the same way:
  readable long views, standouts, the overview strip. Ported with it.
- `patch_past.py` the Forecast tab's history on top of that, the same way: every
  hour the forecast log holds, how far ahead it was made, the ensemble since 2023.
- `build_data.py SITE` adds each dataset's coverage to `SITE/windtide.json` and
  writes `SITE/windtide_all.json`, the whole wind and tide archive.
- `build_past.py SITE` writes the history's three files, `forecast_all.json`,
  `trains_all.json` and `ensemble_all.json`, from this repo's `data/`, holding
  nothing newer than `SITE/forecast.json`.
- `build_page.py SITE` writes `SITE/index.html`: the patched page with every
  other card off and the clock held at the data's (`mock_head.html`,
  `mock_foot.html`: mock only, never ported).

To rebuild: put the published payloads (now, forecast, measured, series,
series_all, windtide, origins, buoys, buoys_all, quotes: the
`nado-waves-forecast` files) in an empty folder SITE, run `build_data.py SITE`
and `build_past.py SITE`, then `build_page.py SITE`, and serve the folder over HTTP.
