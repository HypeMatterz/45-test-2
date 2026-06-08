# QS 45 Final Project

This repository contains the data pipeline, analysis notebooks, figures, and website for a survey experiment on how voice gender, artificiality, and statement topic shape trust in AI-generated voices. The current analysis dataset has 1,991 respondents and 11,946 respondent-by-treatment observations.

## Project Structure

```text
.
|-- data/
|   |-- raw_data/                 # Original Qualtrics and PureSpectrum CSVs
|   |-- combined_data/            # Combined survey data
|   `-- processed_data/           # Final cleaned analysis dataset
|-- code/
|   |-- 01_data_combining/        # Notebook that merges raw data sources
|   |-- 02_data_prep/             # Notebook that filters, reshapes, and recodes data
|   `-- 03_analyses/              # Figure notebooks, helpers, model outputs, figures
`-- website/                      # React/Vite project for presenting findings
```

The active pipeline is:

```text
raw Qualtrics CSV + raw PureSpectrum CSVs
  -> code/01_data_combining/00_combine_data.ipynb
  -> survey_data2.csv
  -> code/02_data_prep/01_data_prep.ipynb
  -> Main_Data_long_clean_std.csv
  -> code/03_analyses figure notebooks
  -> figures/figure1.png through figures/figure4.png
```

## Running The Notebooks

The notebooks use relative file paths. Open each notebook from its own folder, or set the notebook working directory to the folder that contains the notebook before running cells.

Recommended order:

1. `00_combine_data.ipynb` in `01_data_combining/`
2. `01_data_prep.ipynb` in `02_data_prep/`
3. `figure1a_model.r`, `figure1b_model.r`, `figure4_model.R`, `figure4a_model.r`, and `figure4b_model.r` in `03_analyses/002a Mixed Effects Models/`, if regenerating CLMM model CSVs
4. `02figure1.ipynb` in `03_analyses/`
5. `03figure2.ipynb` in `03_analyses/`
6. `04figure3.ipynb` in `03_analyses/`
7. `05figure4.ipynb` in `03_analyses/`

Key final files are also mirrored in `data/combined_data/` and `data/processed_data/` for project-level access.

## Active Notebook Inputs, Function, And Outputs

| Notebook | Inputs | Function | Outputs |
|---|---|---|---|
| `code/01_data_combining/00_combine_data.ipynb` | `survey_48655753_0.csv`, `survey_48563338_0.csv`, `survey_47776015_0.csv`, and `survey_data.csv` in `code/01_data_combining/` | Stacks the three PureSpectrum files, selects and renames respondent metadata columns, inner joins PureSpectrum metadata to Qualtrics survey rows on `transaction_id`, and reattaches the two Qualtrics metadata rows. | `pureSpectrum_data.csv` with 7,897 rows and 88 columns; `survey_data2.csv` with 6,890 rows and 118 columns. A project-level copy of the combined file is in `data/combined_data/survey_data2.csv`. |
| `code/02_data_prep/01_data_prep.ipynb` | `survey_data2.csv` in `code/02_data_prep/` | Skips Qualtrics metadata rows; drops administrative columns; fixes rating column names; recodes agreement ratings; filters for consent, completion, attention check, duration, and straightlining; computes treatment presentation order; extracts topic, voice gender, and artificiality; recodes social media variables; reshapes from respondent-level wide data to respondent-by-treatment long data; cleans column names; creates age and income groups, dummy variables, binary recodes, topic categories, and standardized variables. | `Main_Data.csv` with 1,991 respondent rows; `Main_Data_long.csv` with 11,946 respondent-by-treatment rows; `Main_Data_long_clean.csv`; `Main_Data_long_clean_std.csv` with 11,946 rows, 1,991 unique respondents, and 99 columns. A project-level copy of the final analysis dataset is in `data/processed_data/Main_Data_long_clean_std.csv`. |
| `code/03_analyses/02figure1.ipynb` | `002a Mixed Effects Models/figure1a_data.csv` and `002a Mixed Effects Models/figure1b_data.csv` | Reads coefficient tables from mixed-effects ordered-logit models, relabels variables, keeps treatment variables, and creates side-by-side forest plots for agreement and trust. | `figures/figure1.png`. |
| `code/03_analyses/03figure2.ipynb` | `Main_Data_long_clean_std.csv` in `code/03_analyses/` | Fits a CatBoost regression model predicting `Trust` from artificiality, voice gender, topic, respondent gender, age group, political views, income group, and region. Uses grouped 5-fold cross-validation by `ResponseId`, then computes SHAP values for the final model and plots predictor importance. | `figures/figure2.png`, printed grouped cross-validation metrics, printed mean absolute SHAP importances, and CatBoost training logs under `catboost_info/`. |
| `code/03_analyses/04figure3.ipynb` | `Main_Data_long_clean_std.csv` in `code/03_analyses/` | Computes observed mean trust by artificiality and voice gender, then computes the difference in mean trust between clips perceived as AI and not perceived as AI by voice gender. Combines both summaries into a two-panel plot. | `figures/figure3.png`. |
| `code/03_analyses/05figure4.ipynb` | `002a Mixed Effects Models/figure4_plota_plot_data.csv` and `002a Mixed Effects Models/figure4_plotb_plot_data.csv` | Reads CLMM contrast output from `Trust ~ Voice_Gender * Artificiality * Topic + covariates + (1 | ResponseId)`, renames estimate and confidence interval columns, and plots the predicted male-minus-female trust gap across artificiality levels overall and by topic. | `Outputs/figure4.png` and `figures/figure4.png`. |

## Model And Helper Files

`code/03_analyses/002a Mixed Effects Models/` contains the R mixed-effects ordered-logit workflow that creates several CSV inputs used by the Python figure notebooks:

| File | Role |
|---|---|
| `helper_mixed_ordered_logits.r` | Shared R helper code for the CLMM models. |
| `figure1a_model.r` | Generates agreement model output used by `02figure1.ipynb`. |
| `figure1b_model.r` | Generates trust model output used by `02figure1.ipynb`. |
| `figure4_model.R`, `figure4a_model.r`, `figure4b_model.r` | Generate predicted trust-gap contrast data used by `05figure4.ipynb`. |

Python helper files in `code/03_analyses/` support plotting and model parsing:

| File | Role |
|---|---|
| `helper_forest_plots.py` | Forest plot helpers for coefficient tables. |
| `helper_obs_means_plots.py` | Observed-mean plotting helpers. |
| `helper_ordered_logits.py` | Ordered-logit parsing and fitting helpers. |
| `style_configs.py` | Shared plotting style constants. |

## Website

The `website/` folder contains a React/Vite project that presents the findings with the generated figures. To preview it:

```bash
cd website
npm install
npm run dev
```

The generated figure files used by the website are stored in `website/figures/` and `website/public/`.
