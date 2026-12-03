"""Display Group 5's reported ML evidence. This module does not fit or score a model."""
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from analytics import BLUE, TEAL, ORANGE
from chart_utils import importance_chart, decile_chart, add_right_labels, PLOT_CONFIG, DATA_BLUE

ROOT = Path(__file__).resolve().parent
GREY = "#7B8794"
ROLE_COLORS = {"Host can change": ORANGE, "Fixed or hard to change": BLUE, "Control": GREY}


def render_ml(style):
    path=ROOT/"data"/"ml_evidence.json"
    if not path.exists():
        st.warning("Group 5's ML evidence file is missing. Restore data/ml_evidence.json from the dashboard update.")
        return
    e=json.loads(path.read_text())
    test=e["test"]["Gradient Boosting (test)"]
    st.subheader("What does the model add beyond the descriptive patterns?")
    st.markdown("Compare model performance, explore what influences predictions, then connect the results to top-rated listings.")
    st.info("Model scope: the full June rated-listing evaluation sample. Sidebar filters change the descriptive views; "
            "they do not recalculate the results below.")
    st.caption("Source: Group 5’s regression notebook · 34 inputs · 45,252 training / 11,314 validation / 14,142 test listings.")
    m1,m2,m3,m4=st.columns(4)
    m1.metric("Test R²",f"{test['R2']:.3f}",help="Variance explained relative to predicting the test-set mean. This is not classification accuracy.")
    m2.metric("Test MAE",f"{test['MAE']:.3f}",help="Mean absolute prediction error, measured in rating points. Lower is better.")
    m3.metric("Test RMSE",f"{test['RMSE']:.3f}",help="Prediction error in rating points, with greater weight on large errors. Lower is better.")
    m4.metric("Top-rating ROC-AUC",f"{e['test_top_rating_roc_auc']:.3f}",help="Uses predicted numerical rating to rank top-rated versus other rated listings. This is not a calibrated probability or accuracy.")
    st.caption("Selected model: Gradient Boosting. It predicts the numerical overall rating; observed ratings ≥4.8 define the top-rated group.")
    view=st.radio("Explore the model evidence",["Performance","What matters","Explain predictions","Top-rating goal"],horizontal=True,key="ml_view")

    if view=="Performance":
        st.markdown("### Three models, compared on the same validation sample")
        metric=st.selectbox("Compare models using",["Validation RMSE","Validation MAE","Validation R2"],key="ml_metric")
        t=pd.DataFrame(e["validation"])
        high=metric.endswith("R2")
        fig=go.Figure(go.Bar(x=t[metric],y=t.Model,orientation="h",
            marker=dict(color=DATA_BLUE,line=dict(color=["#243C51" if x==e["selected_model"] else "#8DBBD6" for x in t.Model],width=[2 if x==e["selected_model"] else .7 for x in t.Model])),
            
            hovertemplate="%{y}<br>"+metric+": %{x:.4f}<extra></extra>"))
        fig.update_yaxes(autorange="reversed",automargin=True)
        fig.update_xaxes(title=metric.replace("R2","R²")+(" · higher is better" if high else " · rating points, lower is better"))
        style(fig,360)
        add_right_labels(fig,t.Model,[f"{x:.3f}" for x in t[metric]])
        st.plotly_chart(fig,width="stretch",theme=None,config=PLOT_CONFIG,key="ml_comparison")
        st.caption("The outlined bar is the selected model. Model selection uses validation results. The test cards above describe the selected model after refitting on training + validation, not these validation scores.")
        improvement=100*(1-test['RMSE']/e['test']['Predict the mean']['RMSE'])
        st.success(f"The selected model’s reported test RMSE is about {improvement:.0f}% below the mean-prediction baseline "
                   f"({test['RMSE']:.3f} versus {e['test']['Predict the mean']['RMSE']:.3f} rating points). "
                   "Its modest R² means substantial rating variation remains unexplained.")
        with st.expander("Training fit and errors: original notebook figures"):
            choice=st.selectbox("Inspect a diagnostic",["Training curves","Predicted versus actual","Residuals"],key="ml_diagnostic")
            key={"Training curves":"training_curves","Predicted versus actual":"predicted_actual","Residuals":"residuals"}[choice]
            st.image(str(ROOT/e['images'][key]),width="stretch")
        with st.expander("Read the model comparison table"):
            st.dataframe(t.round(4),hide_index=True,width="stretch")

    elif view=="What matters":
        st.markdown("### Which information does the selected model rely on?")
        detail=st.radio("Show importance for",["Areas a host can review","Top 12 reported features"],horizontal=True,key="ml_importance")
        if detail=="Areas a host can review":
            t=pd.DataFrame(e['host_group_importance'])
            fig=importance_chart(t,"group","drop",style)
            st.plotly_chart(fig,width="stretch",theme=None,config=PLOT_CONFIG,key="ml_group_importance")
            st.info("Booking rules and availability have the largest reported grouped importance among the four host-changeable areas, "
                    "followed by pricing and amenities. This ranks the model’s reliance on information; it is not a prescription to block nights or raise prices.")
        else:
            t=pd.DataFrame(e['importance_top12'])
            st.plotly_chart(importance_chart(t,"label","importance",style,True),width="stretch",theme=None,config=PLOT_CONFIG,key="ml_feature_importance")
            st.info("Host portfolio size and review count lead the reported individual-feature importance. "
                    "Use host context for comparison rather than treating every important feature as something a host should change.")
        st.caption("Validation set · estimator fitted on the training sample · five permutations. Whiskers show standard deviation across shuffles, not confidence intervals. "
                   "Importance gives magnitude of reliance, not direction, and group importances are not additive shares of explained variance.")
        st.download_button("Download displayed importance table",t.to_csv(index=False).encode(),
                           file_name="group5_reported_importance.csv",mime="text/csv")

    elif view=="Explain predictions":
        st.markdown("### How does the model arrive at a rating?")
        choice=st.selectbox("Choose an explanation",["Average model response (partial dependence)","Feature contributions across listings (SHAP)","One listing’s explanation (SHAP waterfall)"],key="ml_explanation")
        key={"Average model response (partial dependence)":"partial_dependence",
             "Feature contributions across listings (SHAP)":"shap_summary",
             "One listing’s explanation (SHAP waterfall)":"shap_waterfall"}[choice]
        st.image(str(ROOT/e['images'][key]),width="stretch")
        if key=="partial_dependence":
            st.info("The amenity curve rises on average; the price curve flattens and turns down at the high end. "
                    "These are average model responses across 3,000 development listings, not an estimated benefit of changing one real listing.")
            st.caption("Each panel uses its own vertical scale. Do not compare visual steepness across panels to rank importance. Shaded areas are not confidence bands.")
        elif key=="shap_summary":
            st.info("Each dot is a listing. Position shows how a feature contributes to the model output; "
                    "pink/red means a higher feature value and blue means a lower value in this original SHAP figure. "
                    "A dot to the right contributes toward a higher prediction.")
            st.caption("Original figure from Group 5’s notebook, with its own labelled SHAP colour scale. These colours describe feature values, not whether a listing is top-rated. Categorical codes do not imply a meaningful low-to-high ordering.")
        else:
            st.info("This is one example from Group 5’s saved SHAP output, not the listing selected by a sidebar filter. "
                    "The waterfall starts at the model’s reference output and adds feature contributions to explain that example’s prediction.")
        st.caption("These explanations describe the fitted model. They do not establish that changing a feature causes a rating improvement.")

    else:
        st.markdown("### Does a higher predicted rating help identify top-rated listings?")
        t=pd.DataFrame(e['deciles'])
        cm=e['confusion_matrix'];tn,fp=cm[0];fn,tp=cm[1]
        test_share=100*(tp+fn)/sum(map(sum,cm))
        fig=decile_chart(t,test_share,style)
        st.plotly_chart(fig,width="stretch",theme=None,config=PLOT_CONFIG,key="ml_deciles")
        st.caption(f"14,142 test listings · thin black dashed line = test-sample top-rated share ({test_share:.1f}%). Shares and mean ratings are reproduced at the saved table’s rounded precision.")
        st.info("The highest predicted-rating decile has 87.2% top-rated listings, compared with 37.1% in the lowest. "
                "The model separates broad groups, while individual predictions remain uncertain; the intermediate deciles are not perfectly ordered.")
        with st.expander("What happens when we turn the ranking into a yes/no decision?"):
            st.image(str(ROOT/e['images']['confusion_precision_recall']),width="stretch")
            a,b=st.columns(2)
            a.metric("Precision at the reported cutoff",f"{100*tp/(tp+fp):.1f}%")
            b.metric("Recall at the reported cutoff",f"{100*tp/(tp+fn):.1f}%")
            st.caption("Actual top-rated status uses 4.8. The prediction cutoff is approximately 4.76, selected on validation data. "
                       "Precision and recall here are calculated from the saved confusion-matrix counts; the original curve is reproduced from the notebook, not regenerated from unavailable predictions.")
            st.markdown("**Precision:** among listings flagged as top-rated, how many really are? "
                        "**Recall:** among truly top-rated listings, how many did the model flag?")

    with st.expander("Evaluation scope and limitations"):
        st.markdown("These results are extracted from **Priya_ML_Regression_Visualizations.ipynb**, without retraining. "
                    "The workflow tunes models with five-fold cross-validation on training data, selects a model on validation data, "
                    "and refits on 56,566 development listings before testing on 14,142 held-out listings.")
        for text in e['limitations']:st.markdown("- "+text)
        st.caption(e['precision_note'])
        st.code("Notebook SHA-256: "+e['source_sha256'])
    st.download_button("Download the reported ML evidence",path.read_bytes(),file_name="group5_ml_evidence.json",mime="application/json")
