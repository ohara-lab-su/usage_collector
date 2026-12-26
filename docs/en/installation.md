# Installation and deployment

[Home](index.md) · [日本語](../ja/installation.md)

Requires Python >=3.10. From the public source repository run `python -m pip install .`. Normal dependencies include PySide6, matplotlib, requests, PyYAML and Google Analytics Data API libraries.

Run `usage_collector install scripts` in your operations directory to create editable `scripts/collect.py`, `scripts/plot.py`, `scripts/settings.yml`, and `collect.yml`. Installation aborts if any target exists.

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

Local GA4 access uses Google ADC; `GOOGLE_APPLICATION_CREDENTIALS` may point to a JSON key. Never commit credentials. PyPI Stats requires no authentication.
