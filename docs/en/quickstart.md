# Quick start

[Home](index.md) · [日本語](../ja/quickstart.md)

```bash
python -m pip install .
usage_collector install scripts
python scripts/collect.py --config scripts/settings.yml --source pypi --output data
python scripts/plot.py --data data
```

Edit `pypi.packages` in `scripts/settings.yml`. GA4 requires a property ID and ADC.

```bash
python scripts/collect.py --source ga4 --ga4-days 3 --output data
python scripts/plot.py --fetch --branch data --data fetched
```

`--fetch` overwrites matching files, so the example uses a separate `fetched/` directory. It imports CSV from the Git data branch; local CSV analysis does not require Git. `usage_collector install collect` and `install plot` install individual editable scripts. `usage_collector run collect --source pypi --config scripts/settings.yml` runs a packaged script without copying it.
