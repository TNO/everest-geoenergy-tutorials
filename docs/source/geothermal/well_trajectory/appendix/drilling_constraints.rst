.. _drilling_constraints:

Appendix D: Drilling constraints
================================

When optimizing well trajectories, the design space is bounded by physical and operational limits that govern what can safely and economically be drilled. The most commonly used drilling constraints are described below.

**Well length**

Measured depth (MD) is the total length of the wellbore along its path from the surface drilling location to the tip of the well. Longer wells generally allow access to more of the reservoir but increase drilling costs, casing requirements, and mechanical risk. The reservoir section length of the well (reservoir contact length) is of particular interest for geothermal applications because it directly controls the heat exchange area and therefore the thermal output of the doublet. For horizontal or strongly deviated wells in particular, it can be desirable to impose a maximum reservoir contact length to limit drilling costs and reduce friction pressure drop along the wellbore.

**Dogleg severity**

Dogleg severity (DLS) quantifies the rate of directional change in a wellbore, expressed in degrees per 30 m. High DLS values increase the bending stress on the drill string and casing, elevate torque and drag, and raise the risk of wellbore instability. In practice, a maximum DLS is imposed to keep the well path smooth enough for safe and cost-effective drilling operations. Typical maximum values are 2 to 6 deg/30 m depending on the well design and target depth.

**Inclination and azimuth**

Inclination is the angle between the wellbore axis and the vertical direction, measured in degrees. Azimuth describes the horizontal direction of the well, measured clockwise from North. Together they define the 3D trajectory of the wellbore. High inclination angles generally increase operational complexity and the risk of drilling difficulties. In practice, a maximum inclination is imposed to limit operational complexity and drilling risk. Azimuth constraints are commonly set to avoid intersecting existing wells, faults, or protected zones.

**Directional Difficulty Index (DDI)**

The Directional Difficulty Index (DDI) is a dimensionless scalar that provides a first-pass assessment of the overall complexity of a directional well trajectory. Unlike single metrics such as maximum inclination or average DLS, DDI combines total depth, horizontal-to-vertical reach ratio, and tortuosity into one index:

.. math::

   \text{DDI} = \log\!\left[ TD \times \frac{\text{AHD}}{\text{TVD}}
   \times \text{TORT} \right]

where:

* :math:`TD` is the total measured depth of the well [m],
* :math:`\text{AHD}` is the actual horizontal displacement, i.e., the horizontal distance from the surface location to the bottomhole location projected onto the surface plane, computed as :math:`\sqrt{N^2 + E^2}` from survey North/East coordinates [m],
* :math:`\text{TVD}` is the true vertical depth [m],
* :math:`\text{TORT}` is the tortuosity, defined as the cumulative sum of dogleg severity weighted by the measured-depth increment along the well, divided by the total measured depth [deg/30 m].

The DDI is classified into four complexity bands:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - DDI range
     - Description
   * - < 6.0
     - Relatively short wells with simple profiles and low tortuosity.
   * - 6.0 – 6.4
     - Short wells with high tortuosity, or standard directional profiles.
   * - 6.4 – 6.8
     - Longer wells featuring relatively tortuous well paths.
   * - > 6.8
     - Long, highly tortuous well profiles carrying a high degree of drilling difficulty.

A key advantage of the DDI is that it captures the combined effect of all major geometric factors: a well can have a moderate inclination and low DLS yet still carry a high DDI if its total horizontal reach is large and its path is tortuous. Conversely, a steeply inclined but straight well will score lower than a shallower but highly meandering trajectory. In general, lower DDI values are associated with simpler, less demanding well profiles, while higher values indicate trajectories that are more challenging and costly to drill.

.. note::

   For further background on DDI and its correlation with torque and drag, see Oag & West (2000) `SPE-59196 <https://doi.org/10.2523/59196-ms>`_.

The DDI can be incorporated into an optimization workflow either as a constraint (by imposing a maximum allowed DDI threshold) or as an objective (by minimizing DDI alongside other objectives).
