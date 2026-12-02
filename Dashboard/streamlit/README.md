# London Airbnb — Group 5 Rating Explorer

Interactive Streamlit dashboard for DATA230 Group 5. It combines descriptive patterns in the June 2026 London snapshot with the group's reported regression results.

## Current status

- Implemented: descriptive filters, population summaries, model comparisons, feature importance, explainability and the top-rating ranking view.
- Peer review received: the ML author reports that the displayed metrics, split sizes, importance values and decile shares match the notebook.
- Presentation cleanup: removed the internal version label, used group attribution in explanatory text, and added a short introduction to the Model evidence flow.
- Still to confirm: final presentation-screen check after this cleanup, report screenshots and design discussion, integration with the other dashboards, and rehearsal.
- Public deployment: pending. No hosted app URL has been verified or added yet.

Peer review confirms agreement with the source notebook; it does not remove the source-model limitations or guarantee a rubric score.

## Run locally

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r Dashboard/streamlit/requirements.txt
python -m streamlit run Dashboard/streamlit/app.py
```

If using the standalone download, run these commands from its folder instead:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If the virtual environment already exists, reuse it. Open the local URL printed by Terminal; keep Terminal open during the demonstration. Stop the server with Control+C.

## Data and definitions

- Source: Group 5's cleaned `listings_clean_eda.csv.gz`, previously cross-checked against the uploaded `Airbnb.csv.gz` June source.
- Original source: 92,638 listings and 90 columns, with scrape dates from June 19 to July 1, 2026.
- Dashboard extract: 70,708 rated listings and 10 fields. Names, free text and unnecessary fields are omitted. Listing IDs remain strings.
- Top-rated: observed overall guest rating >=4.8. There are 39,635 top-rated listings (56.1%). Missing and zero ratings are excluded from this population.
- Observed price comes from retained original price text, rather than capped or imputed modelling values. Missing prices remain missing. These listings remain in rating summaries.
- Wilson intervals describe listing-level uncertainty; they do not adjust for multiple listings belonging to the same host.
- The minimum-group-size control hides small groups from charts, while population cards retain the full filter selection.
- Thin black dashed references show the citywide rated-listing baseline in descriptive charts. The model decile chart uses its separately labelled test-sample baseline.

The compact extract is included; the large original dataset is not needed to launch the app. To regenerate it from the cleaned source, run `prepare_data.py` with the cleaned file path.

## Model evidence

The tab displays saved notebook tables and original figures. It does not train or score a model, and sidebar filters do not recalculate model results.

1. **Performance:** compare Ridge, Random Forest and Gradient Boosting, alongside the mean-prediction baseline, on the same validation sample. Test cards describe the selected final refit.
2. **What matters:** inspect grouped or individual permutation importance on validation data for the training-fitted estimator.
3. **Explain predictions:** inspect original partial-dependence and SHAP figures. The waterfall explains one saved example, rather than a listing chosen by a sidebar filter.
4. **Top-rating goal:** compare observed top-rated shares across predicted-rating deciles in the held-out test sample.

The model predicts numerical overall rating. ROC-AUC assesses how those numerical predictions rank top-rated versus other listings; it is not classification accuracy or a calibrated probability.

**Provenance:** saved results were extracted from `Priya_ML_Regression_Visualizations.ipynb`. The extraction records its original filename and SHA-256 in `data/ml_evidence.json`. The subsequent documentation update on `main` renamed the notebook to `Priya_ML_Regression_Visualizations .ipynb` (with a space before the extension) and clarified limitations; its saved outputs were unchanged. The evidence file retains the original extraction identity.

**Limitations:** some price capping, median fills and property grouping were computed before splitting. Listing splits do not isolate hosts. These choices can make evaluation optimistic; their effect has not been quantified here. Scaling and encoding within the pipelines do not make all preprocessing training-only. Associations, importance and explanations do not establish causal effects. The app preserves these disclosures.

Only saved top-12 individual importance values and four grouped values are exposed as interactive importance tables. Other figures retain their original labelled colours. No predictions or curves have been fabricated. Live scoring or listing-specific evaluation would require additional model or prediction exports, but is unnecessary for this evidence dashboard.

## Design and short demonstration

Interactive bars use light blue, reference lines use thin black dashes, and dark value labels are separated from line work. A dark outline identifies the selected comparison model. Feature roles are written in labels instead of encoded through arbitrary bar colours. Original notebook figures retain their documented colour meanings.

Suggested route:

1. Explain the 4.8 definition and citywide population.
2. Select one borough and explain the changed sample and top-rated share.
3. Compare amenities and increase minimum reviews to check whether the pattern persists.
4. Open Model evidence: compare models, discuss one importance result, and connect the decile view to the top-rated goal.
5. Explain that model metrics stay fixed because they belong to the original evaluation sample.

Select a few insights and rehearse them; do not demonstrate every control.

## Optional public deployment

The supplied presentation and report instructions explicitly require a working GitHub repository link. A hosted app link also makes interactive review easier, but those supplied documents do not explicitly require public hosting.

For Streamlit Community Cloud, select this repository, the branch containing the reviewed dashboard, and `Dashboard/streamlit/app.py` as the entrypoint. The dashboard's `requirements.txt` sits beside the entrypoint. Use a Python version compatible with these dependencies and verify the deployed app before sharing its URL.

Community Cloud runs from the repository root. Data and image paths in the app are anchored to their source files. If the repository has no root Streamlit configuration, copy this folder's `.streamlit/config.toml` to the repository root's `.streamlit/config.toml` to preserve its theme when launched from the root. Do not overwrite an existing shared configuration without checking it.

After deployment, add the actual working URL here and in the presentation; do not substitute a localhost URL. Keep the local app available as a presentation backup.

## Submission checks

- Confirm the final dashboards use the required different tools and presenters, including the restriction on repeating the midterm tool and presenter.
- Add dashboard screenshots and design discussion to the technical report, with authentic contribution evidence.
- Check the separate EDA and ML figure requirements across the project; embedding figures here does not by itself establish compliance.
- Cite datasets, libraries and reused resources, and acknowledge AI assistance as required.
- Update the remaining-work status only after the team has completed each item.

## References

- Supplied DATA230 Final Presentation Requirements and Technical Report Requirements; midterm feedback.
- https://insideairbnb.com/
- https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://plotly.com/python/
