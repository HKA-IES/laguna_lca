# -*- coding: utf-8 -*-

# import built-in module
from typing import List

# import third-party modules
from bw2data.backends import ExchangeDataset, Exchange
import bw2data as bd
import pandas as pd
from bw2data.parameters import ProjectParameter

# import your own module
from .types import activity_string, ImpactCategoryTuple


def get_parameter(name: str) -> ProjectParameter:
    """
    Obtain a parameter by name.

    Parameters
    ----------
    name: str

    Returns
    -------
    parameter: ProjectParameter
    """
    qs = ProjectParameter.select().where(ProjectParameter.name == name)
    candidates = [obj for obj in qs]

    if not candidates:
        raise ValueError(f"No parameter with name {name}")

    return candidates[0]

def get_exchange(id_: int) -> Exchange:
    """
    Obtain an exchange from its id.

    Adapted from bw2data.utils.get_node().

    Parameters
    ----------
    id_ : int
        ID of the exchange.

    Returns
    -------
    exchange: Exchange
        Exchange.
    """
    qs = ExchangeDataset.select().where(ExchangeDataset.id == id_)

    candidates = [Exchange(obj) for obj in qs]

    if not candidates:
        raise ValueError(f"No exchange with id {id_}")

    return candidates[0]

def get_all_exchanges(database: str = "foreground") -> pd.DataFrame:
    """
    Returns a DataFrame containing all exchanges for a given database. This can be useful because many parameters are
    created which only differ by the exchange ID. It is useful to be able to save all exchanges, to know which exchange
     ID corresponds to which exchange.

    Parameters
    ----------
    database: str
        Target database.

    Returns
    -------
    exchanges: pd.DataFrame
        List of all exchanges as a DataFrame.
    """
    exchanges_list = []
    for act in bd.Database(database):
        for exc in act.exchanges():
            try:
                amount_parameter_name = f"exc_{exc.id}_amount"
                amount_parameter = get_parameter(amount_parameter_name)
                exchanges_list.append({"id": exc.id,
                                       "input": activity_string(exc.input),
                                       "output": activity_string(exc.output),
                                       "amount": amount_parameter.amount,
                                       "formula": amount_parameter.formula})
            except ValueError:
                exchanges_list.append({"id": exc.id,
                                       "input": activity_string(exc.input),
                                       "output": activity_string(exc.output),
                                       "amount": exc.amount,
                                       "formula": ""})
    exchanges_df = pd.DataFrame(exchanges_list)
    return exchanges_df

def get_impact_methods() -> List[str]:
    """
    Get all impact methods.

    Returns
    -------
    impact_methods: List[str]
        List of impact methods.
    """
    impact_methods = []
    for ic in bd.methods:
        if ic[1] not in impact_methods:
            impact_methods.append(ic[1])
    return impact_methods

def get_impact_categories(method: str) -> List[ImpactCategoryTuple]:
    """
    Get all impact categories for a given method.

    Parameters
    ----------
    method: str
        Name of the method.

    Returns
    -------
    impact_categories: List[ImpactCategoryTuple]
        List of all impact categories.
    """
    impact_categories = []
    for ic in bd.methods:
        if ic[1] == method:
            impact_categories.append(ic)
    return impact_categories
