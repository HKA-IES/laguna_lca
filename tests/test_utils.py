# -*- coding: utf-8 -*-

# import built-in module

# import third-party modules
import pytest

# import your own module
from laguna import (get_parameter, get_exchange, get_all_exchanges, get_impact_methods,
                    get_impact_categories)
from setup_bw_project import setup_brightway, imported_activities

class TestUtils:

    def test_get_parameter(self, imported_activities):
        parameter = get_parameter("amount_beverage_carton")

        assert parameter.formula == "0.5*some_random_value"

    def test_get_parameter_bad_name(self):
        with pytest.raises(ValueError):
            _ = get_parameter("bad_name")

    def test_get_exchange(self, imported_activities):
        activities = imported_activities

        exchange_expected = [exc for exc in activities[0].exchanges()][0]

        exc_id = exchange_expected.id

        exchange_actual = get_exchange(exc_id)

        assert exchange_actual == exchange_expected

    def test_get_exchange_bad_id(self):
        with pytest.raises(ValueError):
            _ = get_exchange(9223372036854775807) # max value for int64

    def test_get_all_exchanges(self, imported_activities):
        all_exchanges = get_all_exchanges()

        assert len(all_exchanges) == (5 + 1) + (4 + 1)
        assert set(all_exchanges.columns) == {"id", "input", "output", "amount", "formula"}

    def test_get_impact_methods(self):
        impact_methods = get_impact_methods()
        assert len(impact_methods) == 46

    def test_get_impact_categories(self):
        expected_impact_categories = [('ecoinvent-3.12', 'EF v3.1', 'acidification', 'accumulated exceedance (AE)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'climate change', 'global warming potential (GWP100)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'climate change: biogenic', 'global warming potential (GWP100)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'climate change: fossil', 'global warming potential (GWP100)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'climate change: land use and land use change', 'global warming potential (GWP100)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'ecotoxicity: freshwater', 'comparative toxic unit for ecosystems (CTUe)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'ecotoxicity: freshwater, inorganics', 'comparative toxic unit for ecosystems (CTUe)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'ecotoxicity: freshwater, organics', 'comparative toxic unit for ecosystems (CTUe)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'energy resources: non-renewable', 'abiotic depletion potential (ADP): fossil fuels'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'eutrophication: freshwater', 'fraction of nutrients reaching freshwater end compartment (P)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'eutrophication: marine', 'fraction of nutrients reaching marine end compartment (N)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'eutrophication: terrestrial', 'accumulated exceedance (AE)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'human toxicity: carcinogenic', 'comparative toxic unit for human (CTUh)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'human toxicity: carcinogenic, inorganics', 'comparative toxic unit for human (CTUh)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'human toxicity: carcinogenic, organics', 'comparative toxic unit for human (CTUh)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'human toxicity: non-carcinogenic', 'comparative toxic unit for human (CTUh)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'human toxicity: non-carcinogenic, inorganics', 'comparative toxic unit for human (CTUh)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'human toxicity: non-carcinogenic, organics', 'comparative toxic unit for human (CTUh)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'ionising radiation: human health', 'human exposure efficiency relative to u235'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'land use', 'soil quality index'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'material resources: metals/minerals', 'abiotic depletion potential (ADP): elements (ultimate reserves)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'ozone depletion', 'ozone depletion potential (ODP)'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'particulate matter formation', 'impact on human health'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'photochemical oxidant formation: human health', 'tropospheric ozone concentration increase'),
                                      ('ecoinvent-3.12', 'EF v3.1', 'water use', 'user deprivation potential (deprivation-weighted water consumption)')]
        actual_impact_categories = get_impact_categories(method="EF v3.1")
        assert expected_impact_categories == actual_impact_categories
