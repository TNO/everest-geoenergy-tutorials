# EVEREST Geo-Energy Tutorials

Hands-on tutorials that show how [EVEREST](https://everest.readthedocs.io/) can be used for ensemble-based optimization in geo-energy applications. Every tutorial comes with the input data and EVEREST configuration files needed to reproduce its results.

Documentation: <https://tno.github.io/everest-geoenergy-tutorials/>

## Tutorials

| Tutorial | Description | Material | Documentation |
| --- | --- | --- | --- |
| Geothermal well trajectory | Well trajectory optimization of a geothermal doublet with EVEREST, OPM Flow and PyThermoNomics on a synthetic RESERVOIR ensemble (GEO4ALL project). | [geothermal/well_trajectory/](geothermal/well_trajectory/) | [Tutorial documentation](https://tno.github.io/everest-geoenergy-tutorials/geothermal/well_trajectory/) |

More tutorials will be added in the future. Authors and acknowledgements are listed in the README of each tutorial.

## Repository structure

```
docs/source/            Sphinx documentation of all tutorials (mirrors the tutorial folders)
geothermal/             Geothermal tutorials, one subfolder per tutorial
  well_trajectory/      Well trajectory optimization: data, scripts and README
pyproject.toml          Python packages needed to build the documentation
```

Tutorials are grouped by domain and each lives in its own folder with its input data and README, for example `geothermal/well_trajectory/`. The corresponding documentation pages mirror that path in `docs/source/`, for example `docs/source/geothermal/well_trajectory/`.

## Building the documentation locally

With [uv](https://docs.astral.sh/uv/):

```bash
uv run sphinx-build -b html docs/source docs/build/html
```

With pip (the `--group` option needs pip 25.1 or newer):

```bash
pip install --group docs
sphinx-build -b html docs/source docs/build/html
```

Then open `docs/build/html/index.html` in a browser.

## License

[CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) — see [LICENSE](LICENSE).
