.. _reservoir_model:
.. _reservoir_model_well_trajectory_optimization_case:

Appendix A: Reservoir model
===========================

This tutorial uses a synthetic geothermal RESERVOIR model designed for ensemble-based optimization studies that can be run on a standard laptop. Although synthetic, the model reflects key characteristics of Dutch geothermal settings in the West Netherlands Basin.

The reservoir simulations are run with `OPM Flow <https://opm-project.org/>`_ in coupled ``WATER`` + ``THERMAL`` mode.

Regional context
----------------

The model represents a faulted geothermal setting inspired by West Netherlands Basin style geology. It preserves the main structural controls relevant for well trajectory optimization while reducing geological complexity that is not required for this tutorial.

Simulation model
----------------

Grid and active volume
~~~~~~~~~~~~~~~~~~~~~~

The corner-point grid has dimensions **123 x 149 x 28** and spans roughly 2 550 to 3 000 m TVD. To keep runtime practical, the tutorial uses a reduced ``ACTNUM`` focused on the middle fault block.

.. figure:: images/full_model_versus_reduced.png
   :alt: Full model versus reduced active volume
   :align: center

   Comparison of full grid extent (left) and reduced active volume used in the tutorial (right).

Rock and fluid properties
~~~~~~~~~~~~~~~~~~~~~~~~~

Permeability and porosity are provided as 3D property cubes for each realization. The model preserves the key contrast between higher-permeability flow paths and lower-permeability background zones, which drives uncertainty in thermal breakthrough timing and production response.

Fluid and thermal properties are configured for single-phase brine with thermal energy balance, including pressure-temperature dependent flow behavior needed for geothermal production forecasting.

Well configuration
------------------

The base setup is one geothermal doublet:

* **Injector** ``INJ2``
* **Producer** ``PRD2``

The wells are placed in the reduced active block with an initial separation of about **840 m** between wellheads.

Control setup used in the tutorial:

* Producer ``PRD2``: minimum BHP of **225 bar**.
* Injector ``INJ2``: group voidage replacement (``VREP = 1.0``), maximum BHP of **275 bar**, and injection temperature of **30 C**.
* Forecast period: **1 December 2019 to 1 January 2040**.

.. figure:: images/WELLS_TEMP_END.png
   :alt: Reservoir temperature at the end of the simulation period
   :align: center

   Reservoir temperature at the end of the simulation period (1 January 2040) with the ``INJ2`` and ``PRD2`` initial well trajectories entering the reservoir (top view of the first geological realization).

Ensemble used in this tutorial
------------------------------

This tutorial focuses on a selected **10-realization ensemble** located in ``data/geothermal/well_trajectory_geo4all/realizations/``. Structural uncertainty is not the focus here; the selected realizations are intended to capture variability in flow and thermal behavior while keeping runtime manageable.

Permeability variability across selected realizations is shown in figure :ref:`Permeability realizations <fig-permeability-realizations>`.

.. _fig-permeability-realizations:

.. subfigure:: AB|CD
   :width: 100%
   :align: center
   :gap: 6px

   .. image:: images/REAL-1.png
      :alt: Permeability field REAL-1

   .. image:: images/REAL-2.png
      :alt: Permeability field REAL-2

   .. image:: images/REAL-3.png
      :alt: Permeability field REAL-3

   .. image:: images/REAL-4.png
      :alt: Permeability field REAL-4

   Permeability fields for realizations 1, 2, 3, and 4 (vertical exaggeration: 2x).

Shared across realizations:

* Grid geometry and reduced ``ACTNUM`` setup.
* Well naming and base control structure.
* Core thermal-flow model structure.

Varies across realizations:

* Permeability fields (``PERMX``, ``PERMY``, ``PERMZ``).
* Porosity (``PORO``).
* Fault transmissibility multipliers (``MULTFLT``).

Simulation ensemble behavior
----------------------------

Forward simulations of the initial doublet show uncertainty-driven variation in rates, temperatures, and pressures across realizations. Realizations with more conductive flow paths generally show earlier and stronger cooling responses, while less conductive cases preserve production temperature for longer.

.. _fig-ensemble-results:

.. subfigure:: AB|CD
    :width: 95%
    :align: center
    :gap: 8px

    .. image:: images/WWPR_PRD2_initial.png
       :alt: Production rate

    .. image:: images/WBHP_PRD2_initial.png
       :alt: Producer BHP

    .. image:: images/WTICHEA_INJ2_initial.png
       :alt: Injection temperature

    .. image:: images/WTPCHEA_PRD2_initial.png
       :alt: Production temperature

    Simulated doublet performance across the 10-realization ensemble (initial trajectory). Top-left: production rate; top-right: producer BHP; bottom-left: injection temperature; bottom-right: production temperature.
