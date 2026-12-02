# London Airbnb — Streamlit Rating Explorer

Varuna's dashboard foundation for DATA230 Group 5. Uses real June data. No model fitting, invented predictions or substitute model results.

## Current status

Descriptive dashboard and Priya's saved ML evidence are integrated. Final screen review, report screenshots, team integration and rehearsal remain. The ML evaluation limitations are disclosed; dashboard integration does not correct or rerun her modelling.

## Run on a Mac

The download includes a compact, verified data extract, so no large original file is needed to launch the dashboard.

Open Terminal in this folder, then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL Terminal prints (normally http://localhost:8501). Keep Terminal open while using the dashboard. Stop it with Control+C.

In later sessions:

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

## Data and definitions

- Source: Priya's `listings_clean_eda.csv.gz`, independently cross-checked against the uploaded `Airbnb.csv.gz` June source.
- The dashboard extract contains 70,708 rows and 10 fields. It omits names, free text, URLs and other unnecessary columns. Listing IDs are strings to preserve their full precision.
- Target: overall guest rating >=4.8. Population excludes missing and zero ratings. 39,635 positives.
- Observed price is parsed from the retained original `price` text, not the capped or median-filled modelling feature. Missing prices remain missing. Rating summaries retain those listings.
- Filtered summaries are descriptive associations. Wilson intervals do not account for repeated listings belonging to the same host.
- Small groups are hidden from comparisons, not removed from the selected-population metrics or download.
- Dashed purple chart references are the full city's rated-listing baseline, not a new model score.

Recreate the compact file with:

```bash
python prepare_data.py /path/to/listings_clean_eda.csv.gz
```

## ML evidence integrated

The Model evidence tab uses the saved tables and original figure outputs from `Priya_ML_Regression_Visualizations.ipynb`: three regression models plus a mean baseline, selected-model test metrics, individual and grouped importance, partial dependence, SHAP, predicted-rating deciles, and the saved precision-recall/confusion-matrix figure.

- No models were trained to build this dashboard. No test predictions or curves were invented.
- Model outputs describe Priya's evaluation population; sidebar filters do not recompute model metrics.
- Validation importance belongs to the training-fitted estimator; test metrics, partial dependence and SHAP use the final refit.
- Source tables are rounded; reported precision is retained. Only top-12 individual importance and four host-changeable grouped importance values are available as saved tables, so these are the tables exposed interactively.
- Some preprocessing is fitted before splitting and listing splits do not isolate hosts. These are source-model limitations, disclosed in the app. Scaling and encoding are inside her CV pipelines, but that does not make all preprocessing training-only.
- For exact per-listing drilldown, dynamic evaluation filters or live predictions, obtain her keyed held-out predictions or saved model. Those files are not required to display her existing results.

## Optional richer ML handoff

First identify Priya's authoritative final notebook and the model/evaluation population to display. Do not retrain her model just to populate the dashboard. Existing EDA model scores must not silently replace final evaluation results.

Useful exports from her existing work:

1. Model names, evaluation scheme, test population size and computed metrics.
2. Feature-importance table: feature name, importance value, method and model identity.
3. Explainability outputs (such as the existing partial-dependence or SHAP results) plus their interpretation and limitations.
4. If available, held-out predictions keyed by listing ID: true target, predicted probability, evaluation split and model identity. These allow performance curves to be built from real predictions.

A saved model is optional unless adding live scoring. If predictions are unavailable, integrate her verified result tables/figures and label their scope rather than inventing curves.

## Demo route (about two minutes)

1. Explain the 4.8 target, full-city baseline and missing-price coverage.
2. Select a borough or room type; explain how the visible sample changes.
3. Explore amenities or host portfolio, including group sizes and uncertainty.
4. Increase minimum reviews to five and discuss whether the pattern persists.
5. Once integrated, use Model evidence to explain whether these patterns remain useful in multivariate prediction. Model metrics must remain tied to their original evaluation set unless genuinely recalculated from held-out predictions.

## Before submission

- Review the integrated ML evidence, its population labels and source-model limitations with Priya.
- Verify the Streamlit and other final-dashboard tools/presenters differ from each other and from the midterm Tableau presenter.
- Check charts at presentation-screen size. Select insights rather than demonstrating every control.
- Add screenshots and design discussion to the technical report; capture authentic contribution evidence.
- Figures inside the dashboard do not replace the separate EDA and ML figure requirements.
- Cite the data, Python libraries and any reused resources; acknowledge AI assistance as required.

## References

- Course: DATA230 Final Presentation Requirements, pp.2–5; Technical Report Requirements, pp.2–7; supplied midterm feedback.
- https://insideairbnb.com/
- https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart
- https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_data
- https://plotly.com/python/


## Chart readability revision v3 (December 1)

User-requested display: light solid blue bars, thin black dashed reference lines, dark labels above line work. This follows the supplied instructor feedback about readability and meaningful encoding; the exact palette is a project choice.

- Interactive bars use solid light blue `#B8DDF2`, with a dark outline identifying the selected comparison model.
- Reference baselines use a thin 1px black dashed line.
- Horizontal values occupy a separate right-side column and are lifted above error-bar height.
- Decile labels near the benchmark are raised above it; all values have opaque backgrounds. The 53.3% value remains 53.3%, but its text is positioned above the reference so no line cuts through it.
- Feature roles are written in the top-feature labels and retained in hover details and downloads, instead of relying on different fill colours.
- Plotly's automatic Streamlit theme is disabled so it cannot substitute another palette.
- Hover details, filters and model-view controls remain interactive; floating toolbars remain hidden.
- Original notebook images retain their original labelled colours. No data, grouping, metric, model or prediction changed.

The page header must say **LIGHT BLUE / BLACK LINE v3**. Stop and restart Streamlit after installation to reload imported chart modules, then visually check Market overview, What matters and Top-rating goal on the presentation screen.

Checked source totals, chart data, the 53.3% collision case, reference styling, label geometry, all model views and Westminster filtering using Streamlit AppTest. Browser screenshot verification remains to be completed on the user's Mac because the execution environment blocks Chrome's local socket startup.

For GitHub review, publish the app folder on the review branch. Include the compact dashboard dataset and ML evidence; exclude .venv, backups and secrets with the supplied .gitignore. Stage only Dashboard/streamlit so unrelated notebook work is excluded.
