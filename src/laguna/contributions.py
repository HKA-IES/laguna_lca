# -*- coding: utf-8 -*-

# import built-in module
from typing import List, Dict, Any

# import third-party modules
import bw2data as bd
import pandas as pd

# import your own module
from .utils import ImpactCategoryTuple, get_activity_string
from .compute import calculate_scores

def contributions_tree(activity: bd.backends.proxies.Activity,
                       amount: float,
                       impact_category: ImpactCategoryTuple,
                       max_depth: int) -> pd.DataFrame:
    """
    Calculate the contributions tree for a given activity and impact category.

    Parameters
    ----------
    activity: bd.backends.proxies.Activity
        Activity for which the contributions should be analyzed.
    amount: float
        Amount of the activity to consider.
    impact_category: ImpactCategoryTuple
        Brightway tuple of the impact category to consider.
    max_depth: int
        Maximum depth to consider. Must be an integer higher than 0. max_depth=0 considers only the provided activity,
        max_depth=1 the contributions of the exchanges of activity, etc.

    Returns
    -------
    contributions_tree: pd.DataFrame
        Contributions tree in the form of a pandas DataFrame. Each contribution is a row and the columns are
        - activity_name: name of the activity whose contribution is assessed;
        - activity_location: location of the activity whose contribution is assessed;
        - parent_name: name of the parent of the activity whose contribution is assessed;
        - parent_location: location of the parent of the activity whose contribution is assessed;
        - depth: the activity for which the contributions tree is realized sits at depth=0. All of its children are at
        depth=1, and the children of the children at depth=2, etc.;
        - amount: amount of the activity required to fulfill the amount for the target activity;
        - unit: unit in which the amount is given;
        - score: score for the target impact category;
        - contribution: how much the child activity contributes to the overall score.
    """
    # implementation adapted from https://github.com/brightway-lca/brightway2/blob/master/notebooks/Contribution%20analysis%20and%20comparison.ipynb

    # First generate list of all activities down to max_depth, so that we can compute the df_scores all at once. This saves a lot of time.
    activities = [activity]
    def generate_activities_from_exchanges(activity, max_depth: int):
        for exc in activity.technosphere():
            activities.append(exc.input)

            if max_depth > 0:
                generate_activities_from_exchanges(exc.input, max_depth-1)
    generate_activities_from_exchanges(activity, max_depth)
    activities = list(set(activities))

    df_scores, _ = calculate_scores(activities, [impact_category])

    def get_contributions(parent_act: bd.backends.proxies.Activity,
                          act: bd.backends.proxies.Activity,
                          amount: float,
                          depth: int,
                          max_depth: int) -> List[Dict[str, Any]]:
        # Account for waste activities whose reference amount is negative.
        production_amount = list(act.production())[0].amount
        if production_amount < 0:
            amount *= -1

        if amount == 0:
            return []
        contributions = []

        criteria = (df_scores["activity"] == get_activity_string(act)) & (df_scores["impact_category"] == str(impact_category))
        score = df_scores[criteria]["value"].values[0]
        if parent_act is None:
            contributions.append({"activity_name": act["name"],
                                       "activity_location": act["location"],
                                       "parent_name": None,
                                       "parent_location": None,
                                       "depth": depth,
                                       "amount": amount,
                                       "unit": act["unit"],
                                       "score": amount*score})
        else:
            contributions.append({"activity_name": act["name"],
                                       "activity_location": act["location"],
                                       "parent_name": parent_act["name"],
                                       "parent_location": parent_act["location"],
                                       "depth": depth,
                                       "amount": amount,
                                       "unit": act["unit"],
                                       "score": amount*score})

        if depth < max_depth:
            for exc in act.technosphere():
                contributions += get_contributions(act, exc.input, amount*exc.amount/abs(production_amount), depth + 1, max_depth)
        return contributions

    contributions = get_contributions(None, activity, amount, 0, max_depth)
    df = pd.DataFrame(contributions)
    criteria = (df_scores["activity"] == get_activity_string(activity)) & (df_scores["impact_category"] == str(impact_category))
    total_score = amount * df_scores[criteria]["value"].values[0]
    df["contribution"] = df["score"] / total_score

    return df

def grouped_contributions(activity: bd.backends.proxies.Activity,
                       amount: float,
                       impact_category: ImpactCategoryTuple,
                       max_depth: int) -> pd.DataFrame:
    """
    Calculate the grouped contributions for a given activity and impact category. Each exchange can be assigned a group
     (either specify in the imported spreadsheet or the attribute "group" of the exchange). This function sums up the
     contributions of all exchanges belonging in a group. This allows performing an analysis of the contribution of
     different life cycle phases or different categories of exchanges.

    Parameters
    ----------
    activity: bd.backends.proxies.Activity
        Activity for which the contributions should be analyzed.
    amount: float
        Amount of the activity to consider.
    impact_category: ImpactCategoryTuple
        Brightway tuple of the impact category to consider.
    max_depth: int
        Maximum depth to consider. Must be an integer higher than 0. max_depth=0 considers only the provided activity,
        max_depth=1 the contributions of the exchanges of activity, etc.

    Returns
    -------
    grouped_contributions: pd.DataFrame
        Grouped contributions in the form of a pandas DataFrame. Each group is a row and the columns are
        - group: name of the group whose contribution is assessed;
        - score: score for the target impact category;
        - contribution: how much the group contributes to the overall score.
    """
    # implementation adapted from https://github.com/brightway-lca/brightway2/blob/master/notebooks/Contribution%20analysis%20and%20comparison.ipynb

    # First generate list of all activities down to max_depth, so that we can compute the df_scores all at once. This saves a lot of time.

    # Note: this is NOT the same function as in contributions_tree
    activities = [activity]
    def generate_activities_from_exchanges(activity, max_depth: int):
        for exc in activity.technosphere():
            if exc["group"] is not None:
                activities.append(exc.input)
            else:
                if max_depth == 0:
                    raise RuntimeError(f"Max depth reached but no group found.")
                else:
                    generate_activities_from_exchanges(exc.input, max_depth-1)
    generate_activities_from_exchanges(activity, max_depth)

    df_scores, _ = calculate_scores(activities, [impact_category])

    # Note: this is NOT the same function as in contributions_tree
    def get_contributions(act: bd.backends.proxies.Activity,
                          amount: float,
                          max_depth: int = 5) -> Dict[str, Any]:
        # Account for waste activities whose reference amount is negative.
        production_amount = list(act.production())[0].amount
        if production_amount < 0:
            amount *= -1

        if amount == 0:
            return {}
        grouped_contributions = {}

        for exc in act.technosphere():
            if exc["group"] is not None:
                exc_amount = exc.amount
                exc_production_amount = list(exc.input.production())[0].amount
                if exc_production_amount < 0:
                    exc_amount *= -1

                criteria = (df_scores["activity"] == get_activity_string(exc.input)) & (df_scores["impact_category"] == str(impact_category))
                score = df_scores[criteria]["value"].values[0]
                try:
                    # grouped_contributions[exc["group"]] += lca.df_scores[impact_category, str(exc.input.id)]*amount*exc_amount/abs(production_amount)
                    grouped_contributions[exc["group"]] += score * amount * exc_amount / abs(production_amount)
                except KeyError:
                    # grouped_contributions[exc["group"]] = lca.df_scores[impact_category, str(exc.input.id)]*amount*exc_amount/abs(production_amount)
                    grouped_contributions[exc["group"]] = score * amount * exc_amount / abs(production_amount)
            else:
                new_grouped_contributions = get_contributions(exc.input, exc.amount*amount/abs(production_amount), max_depth-1)
                for key, value in new_grouped_contributions.items():
                    try:
                        grouped_contributions[key] += value
                    except KeyError:
                        grouped_contributions[key] = value
        return grouped_contributions

    grouped_contributions = get_contributions(activity, amount, max_depth)
    df = pd.DataFrame(list(grouped_contributions.items()), columns=["group", "score"])
    criteria = (df_scores["activity"] == get_activity_string(activity)) & (df_scores["impact_category"] == str(impact_category))
    total_score = amount * df_scores[criteria]["value"].values[0]
    df["contribution"] = df["score"] / total_score

    return df
