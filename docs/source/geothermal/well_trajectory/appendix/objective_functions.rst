.. _objective_functions:

Appendix B: Objective functions
===============================

This appendix gives the expanded Net Present Value (NPV) formulation used by `PyThermoNomics <https://tno.github.io/pythermonomics/>`_, referenced from the objective function description in the well trajectory tutorial. In its most compact form, the NPV is written as

.. math::

    \mathrm{NPV} = \sum_{t=0}^{N} \frac{\mathrm{I}(t) - \mathrm{T}(t) - \mathrm{C}(t)}{(1+r)^{t}}

where :math:`t` is the year index, :math:`N` is the project lifetime in years, and :math:`r` is the annual discount rate. The income :math:`\mathrm{I}(t)` is proportional to the effective thermal energy contained in the produced water and the applicable heat price,

.. math::

    \mathrm{I}(t) = \mathrm{E_{p,w}}(t) \cdot \mathrm{HP}(t)

where :math:`\mathrm{E_{p,w}}(t)` is the total effective energy contained in the produced water in year :math:`t` and :math:`\mathrm{HP}(t)` is the heat price, which switches from a subsidised feed-in tariff to the regular market price after the configured subsidy period.

The term :math:`\mathrm{T}(t)` represents the yearly taxes, computed from the taxable gross revenue and the tax rate (with linear depreciation of CAPEX over a configurable number of years). The term :math:`\mathrm{C}(t)` collects the total yearly costs and is the sum of the electricity cost of the pumps, the operational expenditure, the loan interest and principal payments, and the equity contribution:

.. math::

    \mathrm{C}(t) = \mathrm{C_{elec}}(t) + \mathrm{C_{opex}}(t) + \mathrm{IP}(t) + \mathrm{PP}(t) + \mathrm{Eq}

The total CAPEX that feeds into the loan, equity, and depreciation terms includes the base capital cost of the heat conversion plant, the drilling cost of all wells (updated dynamically by EVEREST from the optimized well lengths), a contingency fraction, and the cost of the injection pumps. For the fully expanded NPV and LCOE equations, including the CAPEX, depreciation, and tax formulas, see the `PyThermoNomics equations documentation <https://tno.github.io/pythermonomics/equations/NpvAndLcoeEquations/>`_ and the broader `PyThermoNomics documentation <https://tno.github.io/pythermonomics/>`_.

For a full optimization walk-through, see:

* :doc:`../well_trajectory/well_trajectory`
