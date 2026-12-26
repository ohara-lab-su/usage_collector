# usage_collector

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://ohara-lab-su.github.io/usage_collector/en/index.html)
[![ja](https://img.shields.io/badge/lang-ja-yellow.svg)](https://ohara-lab-su.github.io/usage_collector/ja/index.html)

[![GitHub](https://img.shields.io/badge/GitHub-ohara--lab--su%2Fusage_collector-181717?logo=github)](https://github.com/ohara-lab-su/usage_collector/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Documentation-222222?logo=githubpages&logoColor=white)](https://ohara-lab-su.github.io/usage_collector/en/)
[![Ohara Lab](https://img.shields.io/badge/Ohara%20Lab-Home-4B5563?logo=homeassistant&logoColor=white)](https://ohara-lab-su.github.io/index.en.html)

`usage_collector` is a reusable Python library for collecting PyPI Stats and Google Analytics 4 (GA4) reports, maintaining CSV histories, analyzing time series, and visualizing them with PySide6. It is independent of the private repository where actual data and credentials are stored. Python 3.10 or later is required. The original deployment examples date from the 0.0.1 pre-release.

## Architecture

The public library implements `collection.py` (collectors and orchestration), `pypi.py` and `ga4.py` (provider APIs), `csv_store.py` and `history.py` (CSV upsert and optional Git sync), `analysis.py` and `analytics_api.py` (headless analytics), `application.py` and `gui.py` (GUI), and `cli.py` (editable script installation). Operational configuration and collected CSV files belong in a separate **private** `usage_collector_data` repository.

The collectors currently write CSV files to a supplied directory; they are not fully storage-agnostic. `GitHistorySync` is optional, and Git synchronization is not required for local analysis.


The private repository can have any name. The public library needs no access
to it. For local CSV analysis you can omit Git altogether.

## Installation

From the source tree, install the package and check the CLI. The last
command runs the local tests.

```bash
python -m pip install .
usage_collector --help
python -m pytest -q tests
```

To install from the published Git branch instead, use the repository URL.

```bash
python -m pip install 'git+https://github.com/ohara-lab-su/usage_collector.git@main'
```

## Collect and display data

In your private working directory, run `usage_collector install scripts`.
It creates `scripts/collect.py`, `scripts/plot.py`, `scripts/settings.yml` and
`collect.yml`. If any target exists, the command creates none of them.
The individual `install collect` and `install plot` commands copy just one
script into the current directory. The `run` commands execute the packaged
scripts directly.

Set `pypi.packages` in `scripts/settings.yml`. For PyPI alone, run these
commands from the parent of `scripts/`.

```bash
python scripts/collect.py --source pypi --output data
python scripts/plot.py --data data
```

### Collection options

```bash
usage_collector run collect --source pypi --config scripts/settings.yml --output data
usage_collector run collect --config scripts/settings.yml --source ga4 --ga4-days 3 --output data
usage_collector run collect --config scripts/settings.yml --source all --output data

python scripts/collect.py --source pypi --config scripts/settings.yml --output data
python scripts/collect.py --source ga4 --ga4-days 3 --output data
```

Choose `pypi`, `ga4` or `all`. Both `ga4` and `all` require a property ID.
`--ga4-days` takes a positive integer and `--output` names the parent
directory of the CSV reports.

### Display options

```bash
usage_collector run plot --data data
usage_collector run plot --data data --save figure.png
usage_collector run plot --data data --refresh --config scripts/settings.yml

python scripts/plot.py --data data
python scripts/plot.py --data fetched --branch data --fetch
```

`--save` writes a PNG. `--refresh` collects fresh data through the APIs.
`--fetch` copies CSV files from Git and overwrites matching local files.
Omit both options to display local data.

## Settings

```yaml
pypi:
  packages:
    - example-package
    - another-package

ga4:
  property_id: null
```

`Settings(path).load()` requires a path to a YAML mapping. The scripts
default to `settings.yml` beside the running script. Pass `--config` when
using the packaged script with a separate settings file. `GA4_PROPERTY_ID`
takes precedence over `ga4.property_id`. Keep private keys out of YAML.

## PyPI Stats

Public requests to `https://pypistats.org/api/packages/{package}/{report}`
require no credentials. Each report has its own file under `data/pypi/`.

| Report | Grouping |
|---|---|
| `overall.csv` | Daily counts by category (`with_mirrors` and `without_mirrors`) |
| `python_major.csv` | Major Python version |
| `python_minor.csv` | Minor Python version |
| `system.csv` | Operating system |

```csv
date,package,category,downloads
2026-11-01,example-package,without_mirrors,42
```

The update key is date, package and category. Select `without_mirrors` for
counts excluding mirrors. Adding both categories double counts downloads.
The collector returns the number of rows fetched. An HTTP error interrupts
the current report before it is written. Earlier reports remain updated.
The HTTP client propagates the error through `raise_for_status()`.
The default collector does not retry the request.

## GA4 credentials and reports

Enable the Google Analytics Data API and grant the service account read
access to the property. Google Application Default Credentials can use
a local JSON key. Substitute your path and numeric property ID.

```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
export GA4_PROPERTY_ID=123456789
usage_collector run collect --config scripts/settings.yml --source ga4 --output data
```

Each report has its own dimensions and metrics.

| CSV | Dimensions | Metrics |
| --- | --- | --- |
| `ga4/daily.csv` | `date` | `sessions`, `activeUsers`, `screenPageViews` |
| `ga4/pages.csv` | `date`, `pagePath` | `screenPageViews` |
| `ga4/countries.csv` | `date`, `country` | `sessions`, `activeUsers` |
| `ga4/regions.csv` | `date`, `country`, `region` | `sessions`, `activeUsers` |
| `ga4/cities.csv` | `date`, `country`, `region`, `city` | `sessions`, `activeUsers` |
| `ga4/sources.csv` | `date`, `sessionSourceMedium` | `sessions` |
| `ga4/devices.csv` | `date`, `deviceCategory` | `sessions` |

The client pages through `row_count` and converts `YYYYMMDD` to `YYYY-MM-DD`.
The last day is yesterday. A missing report starts with 30 days of history.
Existing reports refresh the requested window, three days by default in the
CLI. This captures late corrections within that window. Older history needs
a separate collection. Use a separate directory per property because the CSV
keys omit the property ID.

## Update and read CSV history

`csv_store.merge_csv(path, rows, fields, keys)` replaces rows with matching
keys and keeps the others. It writes a temporary file in the same directory
and replaces the target with `os.replace`. An empty update retains old rows.

```python
from usage_collector.history import CSVHistory

history = CSVHistory("data")
pypi_rows = history.read("pypi", "overall")
ga4_rows = history.read("ga4", "daily")
print(history.exists(), len(pypi_rows), len(ga4_rows))
```

`read` returns dictionaries with string values or an empty list for a missing
report. `exists()` only checks whether at least one report exists.

## Collection APIs

```python
from usage_collector.collection import CollectionJob, PyPICollector, GA4Collector

job = CollectionJob({
    "pypi": PyPICollector(["example-package"], "data"),
    # "ga4": GA4Collector("123456789", "data", days=3),
})
result = job.collect()
print(result)  # {'pypi': rows fetched}
```

To build the collectors from settings, configure both providers or choose
`source="pypi"`. The Python API also accepts `skip_unconfigured_ga4=True`.

```python
from usage_collector.settings import Settings
from usage_collector.collection import CollectionJob, make_collectors

settings = Settings("scripts/settings.yml").load()
collectors = make_collectors(settings, "data", source="all", ga4_days=3)
result = CollectionJob(collectors).collect()
```

`PyPICollector` accepts an HTTP session and `GA4Collector` accepts a Google
Analytics Data API client. For GA4 rows without CSV output, use
`ga4.fetch(client, property_id, name, start_date, end_date)` or
`GA4ReportClient(client, property_id).fetch(name, start_date, end_date)`.

```python
from usage_collector.analysis import TimeSeries
from usage_collector.history import CSVHistory

rows = CSVHistory("data").read("pypi", "overall")
series = TimeSeries(rows).group(["package", "category"], "downloads",
                                start="2026-11-01", end="2026-11-30")
```

`TimeSeries.group` sums a numeric metric by dimension tuple and day. The
start and end dates are inclusive. The result maps each tuple to its dated
values. When grouping overall downloads, include `category` or filter the
rows to a single mirror category.

## GUI and embedding

```python
from usage_collector.history import CSVHistory
from usage_collector.application import AnalyticsApplication

AnalyticsApplication(CSVHistory("data")).show()
```

PySide6 and Matplotlib display separate PyPI and GA4 windows with charts and
tables for packages, Python versions, operating systems, traffic sources,
devices and pages. The map view requires `world_countries.json`, which is
absent from the published source tree. Local viewing needs no GA4 login.

To embed a view, use `AnalyticsApplication(history).create_window("ga4")`.
The host manages `QApplication` and the event loop. Subclass
`gui.AnalyticsWindow` to customize a view.

## GitHub Actions in the private repository

Place `.github/workflows/collect.yml` in the private operations repository.
The template runs `pip install usage_collector` and commits `data/` to the
checked-out branch. To keep a protected `main` separate from a `data` branch,
adapt the private workflow to read, write and commit CSVs in a checkout of
the history branch. Actions needs write permission on the target branch.

Grant a service account read access to the GA4 property. Store its JSON key
in the `GOOGLE_CREDENTIALS_JSON` Actions secret. Specify the property ID in
the private `scripts/settings.yml` or explicitly pass the `GA4_PROPERTY_ID`
Actions variable to the collection step as an environment variable of the
same name. Defining the repository variable alone does not export it.

The template runs daily at 01:17 UTC and supports `workflow_dispatch`.
It writes the JSON key to the runner's temporary directory and pushes only
when the staged data changes. For PyPI alone, remove the credentials step
in your private workflow and pass `--source pypi` to the collector.

For separate branches, keep the scripts, settings and workflow on `main`.
Check out `origin/data` in a separate worktree, use its `data/` directory
for input and output, and commit and push from that worktree. Check branch
protection and `contents: write` before the first manual run. Verify the
destination branch and filenames after it finishes.

After renaming an operations repository, verify the library installation
source, secrets, variables and first run. Renaming alone does not require
a new service account when using a JSON key. The public repository needs
no access token for the private repository.

### After renaming the data repository

If you renamed the repository containing scheduled jobs to
`usage_collector_data`, point the installation step at the public
`usage_collector` library. An existing service account authenticated
with a JSON key in GitHub Secrets can continue to serve the private job.
Check its Secrets, Variables and the next workflow run in the renamed
repository. The public library needs no access token for the private data.

## Download private history

```bash
python scripts/plot.py --branch data --data fetched --fetch
python scripts/plot.py --data fetched
```

The first command runs `GitHistorySync` in the parent of `scripts/` and
requires read access. It fetches the branch and extracts CSVs under
`data/` from `FETCH_HEAD` without switching branches. Matching local files
are replaced in full. The second command reads the local files directly.
If Git reports an empty tree, check the remote, branch, fetched reference
and the CSV paths under `data/`.

## Data privacy

Keep keys, property IDs and actual CSV histories out of public examples.
Daily aggregates can disclose traffic patterns by country, city, page and
referrer. Check repository history for credentials before publishing.

## Modules and tests

`settings.py` reads YAML. `cli.py` installs and runs scripts. `collection.py`
combines the providers, `csv_store.py` updates files and `history.py` reads
or downloads them. `analysis.py` and `analytics_api.py` aggregate data for
standalone programs and the GUI.

```bash
python -m pytest -q tests
python -m compileall -q src/usage_collector
```

Local tests cover the CLI, collection, storage, Git sync and display paths.
Check live GA4 permissions, Actions secrets and branch rules separately.

## Extending collection

Register an object with a `collect()` method in `CollectionJob` to add a
provider. The CLI and `make_collectors` accept only `pypi`, `ga4` and `all`.
Another provider needs corresponding configuration and CLI support.
The collectors write local CSV files directly. They have no SQLite backend.
Only the private workflow commits and pushes the collected data.

## Analytics without Qt

```python
from usage_collector.history import CSVHistory
from usage_collector.analytics_api import PyPIAnalytics, GA4Analytics

history = CSVHistory("data")
pypi = PyPIAnalytics(history)
print(pypi.downloads("overall", start="2026-10-01"))
ga4 = GA4Analytics(history)
print(ga4.report("countries", "sessions"))
print(ga4.report("pages", "screenPageViews"))
```

Use `pypi.downloads("python_minor")` for Python releases. Choose a GA4 metric
supported by the selected report. Both APIs read the existing CSV history.

## Editable templates

Both installation modes copy the same programs from `src/usage_collector/scripts/`.
The batch installer also copies the YAML and workflow examples from `templates/`.
Editing an installed copy leaves the library unchanged.

See [English docs](index.md), [installation](installation.md), [quick start](quickstart.md), [API reference](api.md), and [Japanese README](https://github.com/ohara-lab-su/usage_collector/blob/main/README.ja.md).


[Installation](installation.md) · [Quick start](quickstart.md) · [API](api.md) · [日本語](../ja/index.md)


```{toctree}
:maxdepth: 2
:caption: Contents

installation
quickstart
api
API reference </autoapi/usage_collector/index>
```
