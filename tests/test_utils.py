# -*- coding: utf-8 -*-

# import built-in module

# import third-party modules
import pytest

# import your own module
from laguna import get_parameter, get_exchange, get_all_exchanges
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
        