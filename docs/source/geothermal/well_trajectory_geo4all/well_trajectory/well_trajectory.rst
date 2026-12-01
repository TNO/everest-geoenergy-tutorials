*********************************
Well Trajectory Optimization
*********************************

A primary goal of geothermal reservoir management is to maximize the economic value of the doublet over its operational lifetime, typically measured by the Net Present Value (NPV) or the Levelized Cost of Energy (LCOE). A key factor influencing performance is the placement and geometry of the wells: the trajectories control the swept volume of hot brine, the risk and timing of thermal breakthrough, and the drilling cost.

This tutorial introduces the EVEREST well trajectory module and demonstrates how to optimize the trajectories of a geothermal doublet while accounting for geological uncertainty across an ensemble of reservoir realizations. The tutorial description is divided into five sections.

1. :ref:`RESERVOIR model overview <RESERVOIR_wt_model_overview>`
2. :ref:`EVEREST well trajectory workflow <EVEREST_workflow_description>`
3. :ref:`OPM Flow input for well path optimization <OPM_input>`
4. :ref:`EVEREST input for well path optimization <EVEREST_input>`
5. :ref:`Optimization experiment results <optimization_results>`

The tutorial files are located in ``data/geothermal/well_trajectory_geo4all/``, and the relative paths in the commands below refer to this folder. A concise model background is available in :ref:`reservoir_model`.

To run this tutorial, `EVEREST <https://everest.tools/>`_, `ResInsight <https://resinsight.org/>`_, and `OPM Flow <https://opm-project.org/>`_ must be installed and available in your environment, and `PyThermoNomics <https://tno.github.io/pythermonomics/>`_ is required for objective-function evaluation.

.. _RESERVOIR_wt_model_overview:

RESERVOIR model overview
========================

The RESERVOIR model is a synthetic geothermal model designed as a laptop-sized test case for ensemble-based workflows. It represents West Netherlands Basin style geology with reduced complexity to keep optimization turnaround practical. The corner-point grid has 123 x 149 x 28 cells and covers roughly 2 550 to 3 000 m TVD. To keep runtime manageable, the tutorial uses a reduced ``ACTNUM`` focused on the middle fault block. Simulations are run with `OPM Flow <https://opm-project.org/>`_ in coupled ``WATER`` + ``THERMAL`` mode.

The EVEREST well trajectory case consists of one geothermal doublet: a cold-water injector ``INJ2`` and a producer ``PRD2`` with wellheads about 840 m apart. The producer uses a minimum BHP of 225 bar, while the injector is controlled with group voidage replacement (``VREP = 1.0``, ``WTEMP = 30 °C``) and maximum BHP of 275 bar. The simulation window is 1 December 2019 to 1 January 2040. The tutorial uses 10 realizations. Permeability for 4 realizations is shown in figure :ref:`Permeability realizations <fig-permeability-realizations>`. The reservoir temperature distribution at the end of the simulation period and the initial trajectories are shown in figure :ref:`Reservoir temperature and initial trajectories <reservoir-figure-doublet>`.

.. _reservoir-figure-doublet:

.. figure:: ../appendix/images/WELLS_TEMP_END.png
    :align: center
    :figclass: align-center

    Reservoir temperature at the end of the simulation period (1 January 2040) with the ``INJ2`` and ``PRD2`` initial well trajectories entering the reservoir (top view of the first geological realization).

.. subfigure:: AB|CD
    :width: 100%
    :align: center
    :gap: 6px

    .. image:: ../appendix/images/REAL-1.png
       :alt: Permeability field REAL-1

    .. image:: ../appendix/images/REAL-2.png
       :alt: Permeability field REAL-2

    .. image:: ../appendix/images/REAL-3.png
       :alt: Permeability field REAL-3

    .. image:: ../appendix/images/REAL-4.png
       :alt: Permeability field REAL-4

    Permeability fields for realizations 1,2,3 and 4 (vertical exaggeration: 2x).

Objective function - Optimizing Net Present Value
--------------------------------------------------

The economic objective function used in this tutorial is the Net Present Value (NPV), computed by the `PyThermoNomics <https://tno.github.io/pythermonomics/>`_ package. PyThermoNomics is a Python package developed to evaluate the techno-economics of geothermal doublets from simulator output, and is called from the EVEREST forward model after each reservoir simulation. In its most compact form, the NPV is written as

.. math::

    \mathrm{NPV} = \sum_{t=0}^{N} \frac{\mathrm{I}(t) - \mathrm{T}(t) - \mathrm{C}(t)}{(1+r)^{t}}

where :math:`t` is the year index, :math:`N` is the project lifetime in years, and :math:`r` is the annual discount rate. The income :math:`I(t)` is proportional to the effective thermal energy contained in the produced water and the applicable heat price, :math:`T(t)` are the taxes and :math:`C(t)` represents all other costs. For the fully expanded NPV and LCOE equations, including the CAPEX, depreciation, and tax formulas, see :doc:`../appendix/objective_functions`, the `PyThermoNomics equations documentation <https://tno.github.io/pythermonomics/equations/NpvAndLcoeEquations/>`_, and the broader `PyThermoNomics documentation <https://tno.github.io/pythermonomics/>`_.

All techno-economic parameters (heat and electricity prices, discount rate, tax rate, loan terms, subsidy period, well cost coefficients, pump cost, lifecycle, etc.) are specified in :file:`pythermonomics_config.yml`. The reservoir simulator output (a UNSMRY-derived CSV) and the optimized well paths are passed to PyThermoNomics through the EVEREST forward model.

.. code-block:: console

   $ cd everest/input/

.. admonition:: Edit the file using the `gedit` editor (or any other editor)

   .. code-block:: console

      $ gedit pythermonomics_config.yml

In this tutorial, the most relevant PyThermoNomics settings are the cost and economic assumptions (well-cost terms, CAPEX/OPEX, financing, and prices).

For the complete option set, see the configuration file directly:

* :download:`pythermonomics_config.yml <../../../../../data/geothermal/well_trajectory_geo4all/everest/input/pythermonomics_config.yml>`

.. _EVEREST_workflow_description:

EVEREST well trajectory workflow
================================

.. _well-path-param:

Well path parametrization
-------------------------

The EVEREST well trajectory module uses five points per well trajectory to describe well paths. The wellhead or platform location (:math:`P_p`) specifies the starting point of the well, while the kick-off point (:math:`P_k`) defines the depth at which the well begins to deviate from a vertical path.  Points (:math:`P_1`), (:math:`P_2`), and (:math:`P_3`) define the well path within the target formation, for example, the formation entry point, midpoint, and well bottom. In this tutorial, the wellhead (:math:`P_p`) and kick-off point (:math:`P_k`) are assumed to be constant, however, both points can be handled as control variables and optimized. An illustration of the guide points is sketched in :numref:`Figure %s <guide_points>` below.

.. _guide_points:

.. figure:: images/well_trajectory/guide_points.png
    :align: center
    :figclass: align-center

    Well path parametrization using guide points.

To ensure the monotonicity of the well trajectories, points (:math:`P_1`) and (:math:`P_3`) are parameterized independently, while the coordinates of (:math:`P_2`) are defined through a projection between (:math:`P_1`) and (:math:`P_3`). The coordinates of (:math:`P_p`), (:math:`P_k`), (:math:`P_1`), and (:math:`P_3`) are specified in the EVEREST configuration file using the Universal Transverse Mercator (UTM) coordinate system (or others, if suitable), where x,y, and z denote:

- *x*: UTM Easting  horizontal position (east–west) in meters
- *y*: UTM Northing horizontal position (north–south) in meters
- *z*: Depth in meters, typically measured from mean sea level

The corresponding coordinates can be, for example, read from ResInsight after one of the geological realizations has been loaded. Note that EVEREST automatically normalizes the coordinates to ensure that all variables are represented on a comparable scale during the optimization process.

The middle point :math:`P_2` is parameterized by ``p2_a``, ``p2_b``, and ``p2_c``:

- ``p2_a`` controls the horizontal deviation of the midpoint. A value close to 0 positions the midpoint closer to the start point :math:`P_1`; a value closer to 1 shifts it toward the end point :math:`P_3`.

- ``p2_b`` determines the curvature of the trajectory between :math:`P_1` and :math:`P_3`. A value of 0 results in a straight-line path. A positive or negative value indicates the direction in which the trajectory bends relative to the baseline.

- ``p2_c`` controls the vertical deviation. A value near 0 places the midpoint at the same depth as :math:`P_3`, while a value near 1 places it at the same depth as :math:`P_1`.

The default values of ``p2_a``, ``p2_b``, and ``p2_c`` are ``a = 0.5``, ``b = 0``, and ``c = 0.5``, which yield a straight line between :math:`P_1` and :math:`P_3`. A sketch of the three-guide-point parameterization is shown below.

.. figure:: images/well_trajectory/workflow_2.png
    :align: center
    :figclass: align-center

    Well trajectory three guide point parametrization. The midpoint :math:`P_2`, parameterized by ``p2_a`` (0 to 1, horizontal position), ``p2_b`` (-0.3 to 0.3, curvature), and ``p2_c`` (0 to 1, vertical position), represents a projected point along the path from :math:`P_1` to :math:`P_3`.

After parametrizing the well trajectories with a set of guide points, EVEREST extrapolates the corresponding well paths and writes them in a format readable by the reservoir simulator. During the optimization process, EVEREST moves the guide points within the given coordinate limits and selected perturbation magnitudes. Based on the updated guide points, the well trajectory module extrapolates the well paths and calculates the corresponding well geometry and perforations to be passed to the reservoir simulator. The data is written to the Eclipse/OPM keywords WELSPECS and COMPDAT. To retrieve the required geometrical and geological input, the .EGRID and .INIT files must be present. In the case of multi-segment wells, the well trajectory module can also generate WELSEGS and COMPSEGS keywords.

.. attention::
    Since the .EGRID and .INIT files are required as input for the well trajectory forward job, the RESERVOIR ensemble realizations used in the optimization must be simulated at least once before launching EVEREST, so that these files are available on disk.

.. figure:: images/well_trajectory/workflow_1.png
    :width: 4161px
    :height: 931px
    :align: center
    :scale: 20
    :figclass: align-center

    EVEREST forward mode: (1) Defining and optimizing guide points, (2) Interpolating well paths, (3) Determining well connectivity in ResInsight, and (4) Passing corresponding keywords to the reservoir simulator.

To determine the grid blocks intersected by the well trajectories, well connections, transmissibilities, and effective Kh factors, EVEREST is coupled to ResInsight. The connection factors are influenced by the geological properties of the intercepted grid block, as well as a geometric correction factor that accounts for the length and position of the well trajectory segment within each intercepted grid block. The geometric factor is derived from projection calculations (see :numref:`Figure %s <workflow-connectivity>`). Furthermore, EVEREST allows users to specify parameters such as wellbore diameter, skin factor, and D-factor.

.. _workflow-connectivity:

.. figure:: images/well_trajectory/workflow_3.png
    :width: 1362px
    :height: 350px
    :align: center
    :scale: 60
    :figclass: align-center

    Computing connectivities using ResInsight

To restrict well trajectory perturbations to geologically meaningful areas, the user defines a bounding box using the min and max coordinates in the EVEREST configuration file. The bounding box prevents the optimizer from stepping outside the predefined region, allowing it to focus the search within the target formation. The corresponding bounding box used in this tutorial is illustrated in :numref:`Figure %s <bounding_box>`. Details on how to define the bounding box are provided in Section :ref:`EVEREST_input`.

.. _bounding_box:

.. figure:: ../appendix/images/cuboid_box.png
    :align: center
    :figclass: align-center

    Bounding box for constraining guide points to restrict well trajectories to the target area.

.. _well-trajectory-internals:

Forward-model outputs
---------------------

The well-trajectory forward model generates the schedule and trajectory files used by OPM Flow in each evaluation. The most relevant outputs are:

* ``<WELL>.SCH`` files with ``WELSPECS`` and ``COMPDAT`` records containing well specifications and completion data.
* ``wellpaths/<WELL>.dev`` files with interpolated well trajectories.

For a compact file-level overview and where these outputs are written, see:

* :doc:`../appendix/well_trajectory_forward_model`

These outputs are also the basis for drilling-constraint calculations. Well geometry and completion information can be post-processed into metrics such as inclination, dogleg severity, and DDI during quality control and results analysis. In case of constraint optimization, a forward job calculates the constraints and outputs its values into files for EVEREST.

.. _OPM_input:

OPM Flow input for well path optimization
==========================================

This section provides only the minimum OPM Flow integration points. The forward model writes well schedule snippets, and the simulation deck must include those files in the schedule section.

* The forward model prints the general specification data for wells (WELSPECS) and the completion specification data (COMPDAT) into files named *INJ2.SCH* and *PRD2.SCH*. Ensure that the OPM Flow schedule section of the simulation file is linked to the output files generated by the forward model.

* Ensure that the WCONPROD section contains an entry for the production well (``PRD2``). Moreover, the injection well is specified in the WCONINJE section, with group voidage replacement configured in the GCONINJE section and the injection temperature in the WTEMP block.

A summary of the modified RESERVOIR_SCHEDULE.INC file is provided below, which includes the two well schedule files and the corresponding WCONPROD, WCONINJE, GCONINJE, and WTEMP keywords.

.. admonition:: Go to

   .. code-block:: console

      $ cd simulator/model/

.. admonition:: Edit the schedule file using the `gedit` editor (or any other editor)

   .. code-block:: console

      $ gedit RESERVOIR_SCHEDULE.INC

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/simulator/model/RESERVOIR_SCHEDULE.INC
    :lines: 1-35

.. _EVEREST_input:

EVEREST input for well path optimization
========================================

After preparing the EVEREST input files, this section presents the two main well trajectory configuration files in detail. File :file:`welltrajectory_experiment.yml` defines the general EVEREST input, including the control variables. File :file:`well_trajectory_config.yml` describes the well trajectory forward model input. The EVEREST control section in :file:`welltrajectory_experiment.yml` defines the coordinates of the injector and producer using three guide points ((:math:`P_1`), (:math:`P_2`), and (:math:`P_3`)). For the two wells of the geothermal doublet, this results in 18 control variables that are optimized. The controls section consists of the following keywords:

* **name (default)**: Assigns the x,y,z coordinates of (:math:`P_1`), (:math:`P_2`), and (:math:`P_3`).
* **perturbation_magnitude**: Standard deviation (in meters) of the Gaussian perturbations used to generate perturbed guide points around the current best guess.
* **min, max**: Sets the minimum and maximum value of the corresponding coordinate to restrict the location of the well trajectory perturbations within a specified rectangular bounding box.
* **variables**:
    *  **name**: Well name for corresponding coordinate.
    *  **initial_guess**: Initial guess for the corresponding coordinate.

.. admonition:: Go to

   .. code-block:: console

      $ cd everest/model/

.. admonition:: Edit the schedule file using the `gedit` editor (or any other editor)

   .. code-block:: console

      $ gedit welltrajectory_experiment.yml

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/everest/model/welltrajectory_experiment.yml
    :language: yaml
    :lines: 11-74

Besides defining the control variables section, the :file:`welltrajectory_experiment.yml` specifies the EVEREST forward model section.

* **well_trajectory**: Executes the well trajectory module and writes the updated WELSPECS and COMPDAT data to the OPM Flow schedule files.
* **flow**: Runs the OPM Flow simulator on the updated deck.
* **convert_summary_to_csv**: A small helper script that converts the ``.UNSMRY`` output into a CSV file consumed by PyThermoNomics.
* **pythermonomics**: Calculates the objective function - in this example, the Net Present Value of the geothermal doublet.

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/everest/model/welltrajectory_experiment.yml
    :language: yaml
    :lines: 115-119

When running EVEREST with constraints you have an extra forward model job: **compute_well_shape_constraints**. This job evaluates the well-shape constraints for the current guide-point configuration. The forward model section for that setup will look like:

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/everest/model/welltrajectory_experiment_constraints.yml
    :language: yaml
    :lines: 126-131

**NOTE**: When running with constraints, you also need to tell EVEREST that there are constraints (i.e., in this case `output_constraints`). That section of the config looks like (for more info see :ref:`drilling_constraints`):

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/everest/model/welltrajectory_experiment_constraints.yml
    :language: yaml
    :lines: 79-85

At each iteration, EVEREST starts from the current best guide-point configuration (the initial guess in the first batch) and generates perturbed guide points around it. These guide points are translated into well coordinates and simulator input files, after which the reservoir simulations are run and the well-shape constraints are evaluated. EVEREST then calculates the objective function, approximates the gradient from the perturbed responses, and updates the guide points in the direction of improved NPV. The process continues until convergence or another stopping criterion is reached, for example the maximum number of batches.

In addition to the EVEREST main configuration file, :file:`well_trajectory_config.yml` defines how well paths are generated and connected to the grid. For this tutorial, the most important part is how wells and platforms are linked: multiple wells can be anchored to one platform, and multiple platforms can be configured for larger projects.

For full configuration options (interpolation, connections, perforation filters, and advanced settings), refer to the EVEREST forward-model documentation.

.. admonition:: Go to

   .. code-block:: console

      $ cd everest/input/

.. admonition:: Edit the file using the `gedit` editor (or any other editor)

   .. code-block:: console

      $ gedit well_trajectory_config.yml

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/everest/input/well_trajectory_config.yml
    :language: yaml
    :lines: 14-34

.. _optimization_results:

Optimization experiment results
================================

Experiment setup
-----------------

Before running EVEREST, prepare the tutorial case in this order:

1. Ensure the tutorial folder ``data/geothermal/well_trajectory_geo4all/`` is available locally, including its ``everest/``, ``simulator/`` and ``realizations/`` subfolders.
2. Verify that EVEREST, OPM Flow, ResInsight and pyThermoNomics are available in your environment.
3. (optional) Run one baseline simulation per realization so ``.EGRID`` and ``.INIT`` files are available for the forward model (NOTE: already done for this tutorial).
4. Make sure ``realization_folder`` in :file:`welltrajectory_experiment.yml` points to the correct downloaded reservoir model directory.
5. Make sure that ``simulator`` section in :file:`welltrajectory_experiment.yml` is set up for your system, whether it is a local machine or a cluster. See the `EVEREST configuration documentation <https://everest.readthedocs.io/en/latest/configuration/index.html>`_ for more details.
6. Run ``everest lint welltrajectory_experiment.yml`` from ``data/geothermal/well_trajectory_geo4all/everest/model/`` (to verify there is no configuration or setup issue with your EVEREST config file(s)).
7. Run ``everest run welltrajectory_experiment.yml`` to start optimization.

Where to find results
-----------------------

After the run finishes, results are written under the ``environment`` paths defined in :file:`welltrajectory_experiment.yml`:

.. literalinclude:: ../../../../../data/geothermal/well_trajectory_geo4all/everest/model/welltrajectory_experiment.yml
    :language: yaml
    :lines: 1-9

Optimization results (objective and gradient history, optimizer logs) are written to ``optimization_output/``, while reservoir simulation results (and all other forward model outputs) are written to ``simulation_output/``, organized as ``simulation_output/batch_<N>/realization_<M>/``. Within each realization folder:

* ``evaluation_0/`` contains the forward-model run of the current best control values (the initial guess, in ``batch_0``).
* ``perturbation_<K>/`` folders contain forward-model runs of the same realization with perturbed control values. These perturbed responses are used to estimate the ensemble (stochastic) gradient that the optimizer uses to update the controls for the next batch.

Each ``evaluation_0`` and ``perturbation_<K>`` folder contains the full set of forward-model outputs described in :doc:`../appendix/well_trajectory_forward_model` (schedule and trajectory files, simulator output, and the PyThermoNomics CSV/NPV output).

How to analyze outputs
----------------------

To analyze a run, inspect objective function value evolution first, then compare simulator responses (rates, temperatures, pressures) for initial versus optimized trajectories. The generated forward-model files (for example ``.SCH`` and ``.dev``) provide the direct link between optimized control variables and simulator behavior; see :doc:`../appendix/well_trajectory_forward_model` for the full file-level overview of the forward-model flow. It can be helpful to visualize the well trajectories in ResInsight, which can be done by loading the ``.dev`` files from the forward-model output folder.

This tutorial uses prepared plotting scripts (in ``data/geothermal/well_trajectory_geo4all/plotting/``) and result figures in ``docs/source/geothermal/well_trajectory_geo4all/well_trajectory/results/`` to summarize unconstrained and constrained runs.

Unconstrained optimization
--------------------------

For the unconstrained case, the ensemble-average objective (NPV) increases by approximately :math:`2.18 \times 10^6` EUR (:math:`+16.5\%`). Over the optimization iterations, candidate solutions are accepted when they improve the objective and rejected otherwise, until convergence is reached or the maximum number of iterations is reached (as in this tutorial). The average NPV evolution is shown in :ref:`Unconstrained case: NPV evolution <fig-unconstrained-npv>`.

.. _fig-unconstrained-npv:

.. figure:: results/unconstrained/plots/optimization/npv.png
    :width: 75%
    :align: center

    Unconstrained case: ensemble-average NPV evolution per batch (accepted and rejected candidates).

The optimized design shows both higher thermal output and higher CAPEX. Across the 10 realizations, the ensemble-average mean thermal power increases by approximately :math:`1.47\,\mathrm{MW}` (:math:`+8.61\%`), while average CAPEX increases by approximately :math:`1.27 \times 10^6` EUR (:math:`+4.84\%`). The CAPEX increase reflects the longer producer trajectory and power-related cost terms, but the additional energy production outweighs this penalty, resulting in a net positive NPV effect. The power and CAPEX distributions are shown in :ref:`Unconstrained case: economics comparison <fig-unconstrained-economics>`.

.. _fig-unconstrained-economics:

.. subfigure:: AB
    :width: 90%
    :align: center
    :gap: 8px

    .. image:: results/unconstrained/plots/optimization/mean_power_MW.png
       :alt: Mean thermal power distribution

    .. image:: results/unconstrained/plots/optimization/capex_euro.png
       :alt: CAPEX distribution

    Unconstrained case: economics comparison (left: mean thermal power distribution, right: CAPEX distribution; initial versus optimal).

The comparison of simulation results indicates another trade-off: the optimal trajectories achieve higher production rates, but also cause earlier cold-water breakthrough (approximately 2 years earlier based on ensemble-average production temperatures). The mean production rate increases by approximately :math:`674\,\mathrm{m^3/d}` (:math:`+11.5\%`), while the mean production temperature decreases after 20 years of operation by approximately :math:`3.13\,\mathrm{C}` (:math:`-3.39\%`). This rate-temperature behavior is shown in :ref:`Unconstrained case: rate statistics <fig-unconstrained-wwpr>` and :ref:`Unconstrained case: temperature statistics <fig-unconstrained-wtp>`.

.. _fig-unconstrained-wwpr:

.. figure:: results/unconstrained/plots/summaries/WWPR_PRD2_stats.png
    :width: 90%
    :align: center

    Unconstrained case: production rate statistics (initial and optimal ensembles).

.. _fig-unconstrained-wtp:

.. figure:: results/unconstrained/plots/summaries/WTPCHEA_PRD2_stats.png
    :width: 90%
    :align: center

    Unconstrained case: production temperature statistics (initial and optimal ensembles).

The only constraint on the trajectories was a maximum dogleg severity of 4 deg/30m. The remaining properties were tracked only for diagnostics and for later comparison with the :ref:`constrained optimization case <constrained-optimization>`. In the optimized solution, the injector becomes less deviated (maximum inclination decreases by approximately :math:`5.6` deg), while the producer is drilled more aggressively (maximum inclination increases by approximately :math:`10.9` deg). The total length of the producer increases by approximately :math:`54` m, and the reservoir section length of the producer increases by approximately :math:`37.7` m, indicating a larger effective contact area that supports the higher rates achieved in the optimal solution. The producer directional drilling index (DDI) also increases by approximately :math:`0.64`, which indicates a more complex trajectory; in practice, a lower DDI is preferred for easier and therefore less risky drilling. It is worth noting that the optimal DDI (≈5.4) remains in the DDI < 6.0 band (simple profiles, low tortuosity; see :ref:`drilling_constraints`). The key well-shape diagnostics are summarized in :ref:`Unconstrained case: well-shape diagnostics <fig-unconstrained-shape>`. It is important to note that multiple factors, including well location, well shape, well spacing, length, depth, and reservoir contact, influence the results, and interpreting any single factor in isolation is not straightforward.

.. _fig-unconstrained-shape:

.. subfigure:: AB|CD
    :width: 95%
    :align: center
    :gap: 8px

    .. image:: results/unconstrained/plots/optimization/max_inclination.png
       :alt: Maximum inclination

    .. image:: results/unconstrained/plots/optimization/length.png
       :alt: Total length

    .. image:: results/unconstrained/plots/optimization/length_in_reservoir.png
       :alt: Length in reservoir

    .. image:: results/unconstrained/plots/optimization/ddi.png
       :alt: Directional drilling index

    Unconstrained case: well-shape diagnostics (top-left: maximum inclination, top-right: total length, bottom-left: length in reservoir, bottom-right: directional drilling index; initial versus optimal).

The trajectory plots in :ref:`Unconstrained case: trajectory cross sections <fig-unconstrained-traj>` confirm this geometric shift from the initial to the optimized layout.

.. _fig-unconstrained-traj:

.. subfigure:: AB
    :width: 95%
    :align: center
    :gap: 8px

    .. image:: results/unconstrained/plots/trajectories/RESERVOIR_INI_3D_LINE.png
       :alt: Initial trajectory cross section

    .. image:: results/unconstrained/plots/trajectories/RESERVOIR_OPT_3D_LINE.png
       :alt: Optimal trajectory cross section

    Unconstrained case: vertical cross-sections of the reservoir through the well locations (left: initial, right: optimal). In both panels, the injector is blue and the producer is red. The cross section shows temperature at the final simulation timestep, i.e., after 20 years of operation.

.. _constrained-optimization:

Constrained optimization
------------------------

In the constrained optimization, we repeat the process with the same initial trajectories but impose a maximum inclination constraint of 70 degrees. In general, a wide range of geometric and operational constraints can be applied during trajectory optimization — including well length, dogleg severity, inclination, azimuth, reservoir contact length, and the Directional Difficulty Index (DDI). A technical overview of these constraints and the DDI is provided in :ref:`drilling_constraints`. For the purpose of this tutorial only maximum inclination is enforced, but the same framework supports any combination of the constraints described there.

The optimization trend is similar to the unconstrained case but more modest due to the applied constraints. The ensemble-average NPV improves by approximately :math:`9.83 \times 10^5` EUR (:math:`+7.43\%`). Ensemble-average mean thermal power increases by approximately :math:`0.43\,\mathrm{MW}` (:math:`+2.52\%`) with a smaller CAPEX increase of approximately :math:`3.60 \times 10^5` EUR (:math:`+1.37\%`). This more conservative average-NPV increase is shown in :ref:`Constrained case: NPV evolution <fig-constrained-npv>`, while the corresponding economics distributions are shown in :ref:`Constrained case: economics comparison <fig-constrained-economics>`.


.. _fig-constrained-npv:

.. figure:: results/constrained/plots/optimization/npv.png
    :width: 75%
    :align: center

    Constrained case: ensemble-average NPV evolution per batch (accepted and rejected candidates).

.. _fig-constrained-economics:

.. subfigure:: AB
    :width: 90%
    :align: center
    :gap: 8px

    .. image:: results/constrained/plots/optimization/mean_power_MW.png
       :alt: Mean thermal power distribution

    .. image:: results/constrained/plots/optimization/capex_euro.png
       :alt: CAPEX distribution

    Constrained case: economics comparison (left: mean thermal power distribution, right: CAPEX distribution; initial versus optimal).

As expected, constrained optimization yields a more conservative trajectory update and a lower upside than the unconstrained case, but still produces a consistent economic improvement over the initial guess. In this tutorial, the optimization is stopped after 10 iterations, so the reported result should be interpreted as a good feasible solution rather than a guaranteed global optimum.

.. _fig-constrained-wwpr:

.. figure:: results/constrained/plots/summaries/WWPR_PRD2_stats.png
    :width: 90%
    :align: center

    Constrained case: production rate statistics (initial and optimal ensembles).

.. _fig-constrained-wtp:

.. figure:: results/constrained/plots/summaries/WTPCHEA_PRD2_stats.png
    :width: 90%
    :align: center

    Constrained case: production temperature statistics (initial and optimal ensembles).

In the initial-versus-optimal comparison, the constrained case shows the same main trends as the unconstrained case: higher power comes with higher CAPEX (:ref:`Constrained case: economics comparison <fig-constrained-economics>`), and higher production rates are accompanied by lower production temperatures at late time (:ref:`Constrained case: rate statistics <fig-constrained-wwpr>` and :ref:`Constrained case: temperature statistics <fig-constrained-wtp>`). The constrained well-shape plots in :ref:`Constrained case: well-shape diagnostics <fig-constrained-shape>` show a smaller geometric change envelope, which is consistent with the lower objective upside.

.. _fig-constrained-shape:

.. subfigure:: AB|CD
    :width: 95%
    :align: center
    :gap: 8px

    .. image:: results/constrained/plots/optimization/max_inclination.png
       :alt: Maximum inclination

    .. image:: results/constrained/plots/optimization/length.png
       :alt: Total length

    .. image:: results/constrained/plots/optimization/length_in_reservoir.png
       :alt: Length in reservoir

    .. image:: results/constrained/plots/optimization/ddi.png
       :alt: Directional drilling index

    Constrained case: well-shape diagnostics (top-left: maximum inclination, top-right: total length, bottom-left: length in reservoir, bottom-right: directional drilling index; initial versus optimal).

Compared with the unconstrained case, the constrained optimization preserves essentially the same economic trend but with lower CAPEX and a less aggressive producer geometry (see :ref:`Constrained case: economics comparison <fig-constrained-economics>` versus :ref:`Unconstrained case: economics comparison <fig-unconstrained-economics>`, and :ref:`Constrained case: well-shape diagnostics <fig-constrained-shape>` versus :ref:`Unconstrained case: well-shape diagnostics <fig-unconstrained-shape>`). The optimal producer remains similar in overall structure, but is shorter than in the unconstrained solution, which generally supports easier drilling; this is also visible in the trajectory cross sections (:ref:`Constrained case: trajectory cross sections <fig-constrained-traj>` and :ref:`Unconstrained case: trajectory cross sections <fig-unconstrained-traj>`). In this context, constrained optimization is a useful strategy to improve economics while keeping well designs less risky from the drilling point of view.

.. _fig-constrained-traj:

.. subfigure:: AB
    :width: 95%
    :align: center
    :gap: 8px

    .. image:: results/constrained/plots/trajectories/RESERVOIR_INI_LINE.png
       :alt: Initial trajectory cross section

    .. image:: results/constrained/plots/trajectories/RESERVOIR_OPT_LINE.png
       :alt: Optimal trajectory cross section

    Constrained case: trajectory cross sections through the wells (left: initial, right: optimal). In both panels, the injector is blue and the producer is red. The cross section also shows temperature at the final simulation timestep after 20 years of operation.

This concludes the well trajectory optimization tutorial.