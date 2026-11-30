.. _well_trajectory_forward_model:

Appendix C: Well trajectory forward model
=========================================

This appendix summarizes the outputs of the ``well_trajectory`` forward model that are most relevant for simulator integration and result interpretation.

Main generated files
--------------------

For each evaluation, the forward model writes files used by the simulator and post-processing workflows.

* ``<WELL>.SCH``: Schedule snippets containing ``WELSPECS`` and ``COMPDAT`` records for each configured well.
* ``wellpaths/<WELL>.dev``: Interpolated well trajectories.
* Log and diagnostic files from the forward-model workflow and connected tools.

How the forward model builds these files
-----------------------------------------

This section walks through, step by step, what happens inside the ``well_trajectory`` forward model between the moment EVEREST perturbs a control variable and the moment the reservoir simulator schedule file contains a fully connected well. It is meant as a reference for adapting this workflow to a different field.

At the start of every forward model call, ``well_trajectory`` reads all nine control JSON files (plus optional ``platform_x/y/k.json`` files, if a platform location is itself optimized) and, for each well, reconstructs the guide points from :ref:`well-path-param`: :math:`P_1` = (``p1_x``, ``p1_y``, ``p1_z``) and :math:`P_3` = (``p3_x``, ``p3_y``, ``p3_z``) are read directly, while :math:`P_2` is projected from :math:`P_1` and :math:`P_3` using ``p2_a``, ``p2_b``, ``p2_c``. The platform location :math:`P_p` and kick-off point :math:`P_k` are then prepended to the trajectory: unless a well's ``platform`` coordinates are themselves optimized, its x, y fall back to :math:`P_1`'s x, y (i.e. the platform sits directly above the first guide point), the platform depth is always 0, and the kick-off depth is taken from the referenced ``platforms:`` entry. The resulting five-point trajectory (:math:`P_p \rightarrow P_k \rightarrow P_1 \rightarrow P_2 \rightarrow P_3`) is written, purely for inspection, to :file:`guide_points.json` in the run path.

For ``interpolation.type: resinsight``, the job launches a ResInsight instance and loads the realization's ``.EGRID``/``.INIT`` files. For each well, it creates a modeled well path, sets its reference point to :math:`P_p`, and appends :math:`P_k`, :math:`P_1`, :math:`P_2`, :math:`P_3` as well targets using the configured ``dogleg`` constraint. ResInsight interpolates the trajectory internally at the resolution given by ``measured_depth_step``, and the resulting path is exported to :file:`wellpaths/<WELL>.dev` (the ResInsight project itself is also saved, as :file:`.model.rsp`, so it can be reopened for visual inspection).

Still inside the same ResInsight session, the job extracts a well log per well, sampling the static/dynamic grid properties requested under ``connections.perforations`` along the intersected cells; filters the sampled depths against each well's ``formations``, ``static``, and ``dynamic`` criteria, keeping only the depth ranges that satisfy all conditions; asks ResInsight to compute the actual grid connections (I, J, K, connection factor, KH, direction, etc.) for the retained depth intervals; and patches the well ``group`` name into the exported WELSPECS record (not natively supported by the ResInsight export) before writing the result to :file:`<WELL>.SCH` in the evaluation directory, for example:

.. code-block:: text

    WELSPECS
       INJ2  GROUP1     65  92  1*     WATER    0.0    STD     STOP  YES    0      SEG   0    /
    /
    COMPDAT
       INJ2   65   92   1    1    OPEN   1*    1.798271E+01   0.30000   1.401092E+03   0.00000   1*     'Z' /
       INJ2   65   92   2    2    OPEN   1*    2.511908E+01   0.30000   1.956539E+03   0.00000   1*     'Z' /
       ...
    /

If a well falls entirely outside the active grid (for instance, if the optimizer perturbed it out of the reservoir), a dummy shut connection is written instead, so the simulation still runs to completion with a near-zero contribution from that well.

How these files are used by the simulator
-----------------------------------------

The generated ``<WELL>.SCH`` files are written to the root of the forward model's evaluation directory, one level above the :file:`simulator/model/` folder where the schedule include file lives. This is why, in the :file:`RESERVOIR_SCHEDULE.INC` listing (see Section :ref:`OPM_input`), the two well files are included with a relative ``../../`` prefix rather than a plain filename.

:file:`RESERVOIR_SCHEDULE.INC` is, in turn, included from :file:`RESERVOIR.DATA` in the same directory, using a plain relative path:

.. code-block:: text

    INCLUDE
      './RESERVOIR_SCHEDULE.INC' /

If you restructure the folder layout for your own field (for example, a deeper :file:`simulator/model/` hierarchy), only the number of ``../`` segments in the ``INCLUDE`` statements for the :file:`.SCH` files needs to change accordingly: the forward model itself always writes its :file:`.SCH` files to the evaluation root.

The simulator deck includes the schedule include file in the normal OPM Flow workflow, so EVEREST-generated well definitions and completions are active in subsequent simulation steps.

Connection to constraints and analysis
--------------------------------------

Constraint checks (for example, directional drilling constraints) and objective calculations depend on these generated well-path and schedule artifacts.

For technical background on available drilling constraints, see:

* :doc:`drilling_constraints`

For a full optimization walk-through, see:

* :doc:`../well_trajectory/well_trajectory`
