# EVEREST Geothermal Tutorials

Tutorials for well-trajectory optimization with [EVEREST](https://everest.readthedocs.io/) using the RESERVOIR geothermal model. EVEREST is coupled with [OPM Flow](https://opm-project.org/) and [PyThermoNomics](https://tno.github.io/pythermonomics/) to optimize the trajectories of a geothermal doublet over an ensemble of 10 reservoir realizations.

## Documentation

The tutorial is published at <https://tno.github.io/everest-geoenergy-tutorials/geothermal/well_trajectory/>. Its source is in [docs/source/geothermal/well_trajectory](../../docs/source/geothermal/well_trajectory); see the [main README](../../README.md#building-the-documentation-locally) for how to build it locally.

## Repository structure

```
README.md
logo_Geo4all.jpg
data/
  RESERVOIR/                  Geothermal ensemble realizations (input files only)
    RESERVOIR_1/ … RESERVOIR_10/
  well_trajectory/            Everest well-trajectory tutorial files
  scripts/                    Plotting scripts for the figures in the documentation
```

## Authors

- Stephan de Hoop ([stephan.dehoop@tno.nl](mailto:stephan.dehoop@tno.nl))
- Eduardo Barros ([eduardo.barros@tno.nl](mailto:eduardo.barros@tno.nl))
- Slawomir Szklarz ([slawomir.szklarz@tno.nl](mailto:slawomir.szklarz@tno.nl))

## License

[CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/) — see [LICENSE](../../LICENSE).

## Acknowledgements

This geothermal well trajectory optimization tutorial was prepared as part of the GEO4ALL project. [innovatie.geothermie.nl/en](https://innovatie.geothermie.nl/en/).

The project was carried out with a PPP program allowance subsidy from the Ministry of Economic Affairs and Climate for TKI Nieuw Gas, Topsector Energy. [www.topsectorenergie.nl](https://www.topsectorenergie.nl).

<img src="logo_Geo4all.jpg" alt="GEO4ALL innovatieprogramma logo" width="250">
