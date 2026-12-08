# LAGUNA: Leveraging AGgregated rankings from Uncertainty Apportioning to accelerate life cycle inventory data collection

![Python](https://img.shields.io/badge/python-3.12|3.13|3.14-blue.svg)

This package implements the LAGUNA method, which leverages uncertainty apportioning to accelerate life cycle inventory 
data collection. Specifically, a foreground database is defined in a spreadhsheet and imported using the package. Then, 
an uncertainty apportioning and a discernibility analysis are conducted to determine which input factors contribute most
to the indiscernibility of the life cycle assessment. Since input factors are ranked distinctly for each impact 
category, we aggregated the rankings based on the discernibility of each impact category. This yields a single ranking
which can be used to determine which input factors to refine in priority.

This package is introduced in a scientific article currently being reviewed.

## Requirements
- Python 3.12, 3.13, 3.14
- brightway25
- numpy
- pyexcel
- pandas
- SALib
- xgboost
- shap

## Install it from the repository

```
pip install git+https://github.com/HKA-IES/laguna_lca
```

## Usage
Examples will be added shortly.

## Development
Please do not hesitate to report bugs and suggest changes or new features. Code contributions are welcome if they have 
been discussed beforehand.

The main goal of this package is to facilitate uncertainty apportioning for Life Cycle Assessment. All new features 
should therefore relate to this goal.

## License
This project is licensed under the MIT License.
