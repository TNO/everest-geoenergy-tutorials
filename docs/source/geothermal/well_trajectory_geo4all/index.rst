EVEREST Geothermal Tutorials
============================

This tutorial shows how `EVEREST <https://everest.readthedocs.io/>`_, coupled with `OPM Flow <https://opm-project.org/>`_ and `PyThermoNomics <https://tno.github.io/pythermonomics/>`_, can be used to set up ensemble-based optimization workflows for geothermal doublets. The tutorial is based on a synthetic reservoir model and is meant to serve as a worked example of optimization workflows applied in the Dutch geothermal sector. Currently only a well trajectory optimization tutorial is available.

Contents
--------

Getting started
~~~~~~~~~~~~~~~

* :doc:`getting_started/download_material` -- how to download the tutorial material, including the RESERVOIR ensemble input files and the Everest configuration files used in the tutorials.
* :doc:`getting_started/how_to_run_everest` -- a short path from the downloaded files to a first EVEREST run, starting from a minimal example before moving to the geothermal case.

Topics
~~~~~~

* :doc:`well_trajectory/well_trajectory` -- optimizing the trajectories of a geothermal doublet to maximize Net Present Value while accounting for geological uncertainty across an ensemble of reservoir realizations.

Appendix
~~~~~~~~

* :doc:`appendix/reservoir_model` -- description of the synthetic RESERVOIR model, inspired by geothermal plays in the West Netherlands Basin.
* :doc:`appendix/objective_functions` -- the expanded Net Present Value (NPV) and LCOE formulation used by PyThermoNomics, referenced from the well trajectory tutorial.
* :doc:`appendix/well_trajectory_forward_model` -- a file-level walkthrough of the ``well_trajectory`` forward model: the outputs it generates, how it builds them, and how they are consumed by the simulator.
* :doc:`appendix/drilling_constraints` -- physical and operational drilling constraints (well length, dogleg severity, inclination/azimuth, and the Directional Difficulty Index) relevant to well trajectory optimization.

.. toctree::
   :hidden:
   :caption: Getting started

   getting_started/download_material
   getting_started/how_to_run_everest

.. toctree::
   :hidden:
   :caption: Topics

   well_trajectory/well_trajectory

.. toctree::
   :hidden:
   :caption: Appendix

   appendix/reservoir_model
   appendix/objective_functions
   appendix/well_trajectory_forward_model
   appendix/drilling_constraints

Acknowledgements
----------------

This geothermal well trajectory optimization tutorial was prepared as part of the GEO4ALL project. `innovatie.geothermie.nl/en <https://innovatie.geothermie.nl/en/>`_.

The project was carried out with a PPP program allowance subsidy from the Ministry of Economic Affairs and Climate for TKI Nieuw Gas, Topsector Energy. `www.topsectorenergie.nl <https://www.topsectorenergie.nl>`_.

.. image:: ../../../../data/geothermal/well_trajectory_geo4all/logo_Geo4all.jpg
   :alt: GEO4ALL innovatieprogramma logo
   :width: 250px
