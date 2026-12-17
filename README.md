# EduPath-ID

Code for the data article **"EduPath-ID: Cross-Campus Dataset of Indonesian Undergraduate and Master's Student Records for Dropout and Graduation Prediction"** (Data in Brief, submitted).

The dataset itself is published in Mendeley Data: https://doi.org/10.17632/zcryf5kpzn.1 (CC BY 4.0). It contains anonymised academic records of 33,922 students from two public universities in East Java, Indonesia, referred to as University A and University B (names withheld at the request of the universities).

## Repository structure

```
EduPath-ID/
├── README.md
├── LICENSE              MIT licence for the code
├── requirements.txt     Python packages and versions
├── data/                put the four CSV files from Mendeley Data here
└── src/
    ├── benchmark.py         three benchmark tasks (technical validation)
    ├── anon.py              k-anonymity check and local suppression (k = 5)
    ├── build_data.py        anonymisation, FinalStatus, and suppression (internal files)
    ├── write_xlsx.py        writes the released XLSX and CSV files (internal files)
    ├── figures_eda.py       Figs. 1–3 of the article
    ├── figure_workflow.py   Fig. 4 of the article
    └── figure_benchmark.py  Fig. 5 of the article
```

## Reproducing the benchmark (Table 7)

```bash
pip install -r requirements.txt
# copy the four CSV files into data/
python src/benchmark.py
```

The script uses the `Fold` column of each sheet: fold *k* is the test set and the other nine folds are the training set. Results are written to `results/benchmark_results.json`.

| Task | Data | Target | Students |
|---|---|---|---|
| 1 | University A, S1_Undergraduate | DropoutStatus = Dropout | 13,552 |
| 2 | University A, S2_Master, cohorts 2015–2022 | final GraduationStatus = Not graduated | 410 |
| 3 | University B, S1 + S2, entry before 2026/2027 | StudentStatus = Non-active | 15,123 |

Models: XGBoost, LightGBM, MLP, DNN (PyTorch), stacking (logistic regression), and soft voting.

## Note on the processing scripts

`build_data.py` and `write_xlsx.py` start from internally harmonised files. The raw extracts contain student names and numbers and are not public, so these two scripts document the anonymisation steps but cannot be run without the internal files. The random seed and the location labels used to group domicile are kept in a private `private_config.json` that is not released, so that the universities cannot be identified.

Anonymisation applied (following the data-release permission of the universities): university names withheld; student names removed; student numbers replaced by numbers in random order; faculty names replaced by codes; parental income and marital status removed; admission routes (4 groups), age, test scores (TPA, TOEFL; 50-point ranges), and domicile (same city / same province / different province or unknown) grouped; GPA rounded to one decimal; course codes replaced by random codes; graduation date replaced by graduation term; and local suppression so that every combination of quasi-identifiers is shared by at least five students (k = 5).

## Citation

Please cite the data article and the dataset (see the article for the full reference).
