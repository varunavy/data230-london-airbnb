"""London Airbnb Streamlit dashboard. Run with: python -m streamlit run app.py"""
from pathlib import Path
import json
import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from analytics import (BLUE, TEAL, ORANGE, load_listings, filter_listings,
                       summarize, pattern_data, default_data_path)
from ml_view import render_ml
from chart_utils import chart_style as style, rate_chart, add_reference, PLOT_CONFIG, DATA_BLUE, TREND_COLOR

from io import BytesIO

# Transparent favicon keeps the browser tab free of a visible icon.
_TAB_ICON = BytesIO(bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000b49444154789c6360000200000500017a5eab3f0000000049454e44ae426082"
))
st.set_page_config(page_title="Group5", page_icon=_TAB_ICON, layout="wide")
st.markdown("""<style>
.stApp {background:#F7F9FC;}
.block-container {padding-top:2.2rem; max-width:1480px;}
h1,h2,h3 {color:#18344C; letter-spacing:-.025em;}
[data-testid="stSidebar"] {background:#EFF3F7;}
[data-testid="stMetric"] {background:white;border:1px solid #E1E7EE;border-radius:12px;padding:16px;}
[data-testid="stMetricLabel"] {color:#53677A;}
[data-testid="stMetricValue"] {color:#18344C;}
div[data-testid="stAlert"] {border-radius:10px;}
</style>""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading the June listings…")
def cached_data(path, modified):
    return load_listings(path)


path=Path(os.environ.get("AIRBNB_DASHBOARD_DATA",str(default_data_path()))).expanduser()
st.caption("DATA230 · GROUP 5 · JUNE 2026 SNAPSHOT")
st.title("What distinguishes top-rated London stays?")
st.markdown("Explore listing patterns, compare similar groups, and connect the findings to the model evidence.")
if not path.exists():
    st.error("The dashboard dataset is missing. Follow the setup instructions in README.md to prepare it.")
    st.stop()
try:
    all_data=cached_data(str(path),path.stat().st_mtime_ns)
except (ValueError, OSError, pd.errors.ParserError) as exc:
    st.error(f"The dashboard data could not be loaded: {exc}")
    st.stop()
baseline=100*all_data.top_rating.mean()
borough_options=sorted(all_data.Borough.unique())
room_options=sorted(all_data["Room type"].unique())
portfolio_options=["1 listing","2–5 listings","6+ listings"]


def reset_filters():
    st.session_state.update(boroughs=[],rooms=room_options,
                            portfolios=portfolio_options,min_reviews=1,min_group=30)


for key, value in {"boroughs":[],"rooms":room_options,"portfolios":portfolio_options,
                   "min_reviews":1,"min_group":30}.items():
    st.session_state.setdefault(key,value)

with st.sidebar:
    st.header("Explore a group")
    st.caption("Filters update descriptive charts, not model performance.")
    st.button("Reset all filters",on_click=reset_filters,width="stretch")
    boroughs=st.multiselect("Borough",borough_options,key="boroughs",placeholder="All boroughs")
    st.caption("Leave Borough empty to include all 33 boroughs.")
    rooms=st.multiselect("Room type",room_options,key="rooms")
    portfolios=st.multiselect("Host portfolio",portfolio_options,key="portfolios")
    min_reviews=st.select_slider("Minimum reviews",options=[1,5,10,25,50],key="min_reviews")
    st.divider()
    min_group=st.select_slider("Minimum listings per chart group",options=[10,30,50,100],key="min_group")
    st.caption("Smaller groups are hidden from comparisons. Listing cards still include the full selection.")
    st.caption("Top-rated = overall guest rating ≥ 4.8. Population: listings with a positive, recorded rating.")

selected=filter_listings(all_data,boroughs or borough_options,rooms,portfolios,min_reviews)
st.caption(f"{len(selected):,} of {len(all_data):,} rated listings selected · citywide top-rated share {baseline:.1f}%")
if selected.empty:
    st.warning("No listings match this selection. Widen a filter or reset all filters.")
    st.stop()
share=100*selected.top_rating.mean()
observed=selected.observed_price_gbp.dropna()
coverage=100*len(observed)/len(selected)
a,b,c,d=st.columns(4)
a.metric("Rated listings",f"{len(selected):,}")
b.metric("Top-rated share",f"{share:.1f}%",f"{share-baseline:+.1f} percentage points vs city",delta_color="off")
c.metric("Median observed nightly price",f"£{observed.median():,.0f}" if len(observed) else "Unavailable")
d.metric("Listings with an observed price",f"{coverage:.1f}%")
st.caption("Price summaries use observed, uncapped prices; missing prices are excluded. No imputed prices are presented as observed prices.")

overview,patterns,models,methods=st.tabs(["Market overview","Rating patterns","Model evidence","About the data"])
with overview:
    st.subheader("Where are top ratings more common?")
    st.caption("Thin black dashed reference = citywide top-rated share. Values are aligned in a separate column; hover for group size and a 95% Wilson interval.")
    left,right=st.columns([1.45,1])
    borough_table=summarize(selected,"Borough")
    eligible=borough_table[borough_table.listings.ge(min_group)]
    with left:
        rank_by=st.radio("Order boroughs by",["Top-rated share","Listing count"],horizontal=True)
        top=eligible.sort_values("rate" if rank_by=="Top-rated share" else "listings",ascending=False).head(12)
        st.caption("Up to 12 boroughs shown; the full summary is available below.")
        if top.empty:st.info("No borough has enough listings for this comparison.")
        else:st.plotly_chart(rate_chart(top,"Borough",baseline),width="stretch",theme=None,config=PLOT_CONFIG,key="borough_chart")
    with right:
        st.markdown("**Room type within your selection**")
        rt=summarize(selected,"Room type")
        rt=rt[rt.listings.ge(min_group)].sort_values("rate",ascending=False)
        if rt.empty:st.info("No room type has enough listings for this comparison.")
        else:st.plotly_chart(rate_chart(rt,"Room type",baseline),width="stretch",theme=None,config=PLOT_CONFIG,key="room_chart")
    st.info(f"Your selection has a {share:.1f}% top-rated share. This describes observed listings; it does not establish that a borough or room type causes a higher rating.")
    with st.expander("View and download the borough summary"):
        export=borough_table.rename(columns={"listings":"Listings","top":"Top-rated listings","rate":"Top-rated (%)",
                      "median_price":"Median observed price (£)","price_coverage":"Price observed (%)",
                      "low":"95% interval lower (%)","high":"95% interval upper (%)","observed_prices":"Observed prices"})
        st.dataframe(export.round(2),hide_index=True,width="stretch")
        st.download_button("Download selected borough summary",export.to_csv(index=False).encode(),
                           file_name="london_airbnb_borough_summary.csv",mime="text/csv")

with patterns:
    st.subheader("Which listing characteristics go with top ratings?")
    st.caption("All charts below follow your filters. They show associations, not predicted improvements.")
    feature=st.selectbox("Compare top-rated share by",["Amenities listed","Host portfolio","Minimum stay","Days available","Review count"])
    table=pattern_data(selected,feature)
    keep=table[table.listings.ge(min_group)].copy()
    hidden=int(table.listings.lt(min_group).sum())
    if keep.empty:
        st.info("No group has enough listings. Widen the selection or lower the minimum group size.")
    else:
        fig=go.Figure(go.Scatter(x=keep.Group.astype(str),y=keep.rate,mode="markers+lines",
                     marker=dict(color=DATA_BLUE,size=13,line=dict(color=TREND_COLOR,width=1.5)),line=dict(color=TREND_COLOR,width=2),
                     error_y=dict(type="data",symmetric=False,array=keep.high-keep.rate,arrayminus=keep.rate-keep.low,color="#000000",thickness=1),
                     customdata=keep[["listings","low","high"]].to_numpy(),
                     hovertemplate="%{x}<br>Top-rated: %{y:.1f}%<br>Listings: %{customdata[0]:,.0f}"
                     "<br>95% interval: %{customdata[1]:.1f}–%{customdata[2]:.1f}%<extra></extra>"))
        add_reference(fig,baseline,"h")
        fig.update_yaxes(title="Top-rated listings (%)",range=[0,100])
        fig.update_xaxes(title=feature)
        st.plotly_chart(style(fig),width="stretch",theme=None,config=PLOT_CONFIG,key="pattern_chart")
        st.caption(f"Thin black dashed reference = citywide share ({baseline:.1f}%). Whiskers = 95% Wilson intervals. {hidden} small group(s) hidden.")
        hi=keep.loc[keep.rate.idxmax()];lo=keep.loc[keep.rate.idxmin()]
        if len(keep)>1:
            st.info(f"In this selection, {hi['Group']} has {hi.rate:.1f}% top-rated listings (n={int(hi.listings):,}), "
                    f"compared with {lo.rate:.1f}% for {lo['Group']} (n={int(lo.listings):,}). "
                    "Other differences between these groups may explain part of the gap.")
        else:st.info("Only one group meets the sample-size threshold; widen the selection to compare groups.")
        if feature=="Amenities listed":st.caption("Amenity count measures what is listed. It does not measure service quality or prove that adding amenities raises ratings.")
        if feature=="Days available":st.caption("Availability is not occupancy: unavailable nights may be booked, blocked by the host, or otherwise unavailable.")
        if feature=="Review count":st.caption("A rating based on very few reviews is less stable. Use the minimum-review filter to check whether a pattern persists.")

with models:
    render_ml(style)

with methods:
    st.subheader("One snapshot. A clearly defined population.")
    st.markdown("**Source:** Inside Airbnb London, June 2026 snapshot. The original file contains **92,638 listings and 90 columns**, "
                "with scrape dates from **June 19 to July 1, 2026**. Group 5’s cleaned EDA retains **70,708 rated listings**.")
    st.markdown("**Target:** an overall rating of **4.8 or higher**. There are **39,635 top-rated listings (56.1%)**. "
                "The population excludes **21,927 missing ratings and 3 zero ratings**.")
    st.markdown("**Price coverage:** **22,038 rated listings (31.2%)** have no observed price. "
                "The dashboard retains these listings in rating comparisons and excludes them from observed-price summaries.")
    st.markdown("**Group definitions:** portfolio size uses `calculated_host_listings_count`, the host’s London listing count in this snapshot. "
                "The cleaned EDA combines hotel and shared rooms. Amenity count uses the listed amenities.")
    st.markdown("**Uncertainty:** whiskers and hover intervals use 95% Wilson intervals. These are descriptive listing-level intervals; "
                "they do not adjust for listings sharing a host, selection bias or multiple comparisons.")
    st.markdown("**Limits:** this is a snapshot of already-rated listings, not a forecast of future guest experiences. "
                "Unrated listings are not represented. Associations and model importance do not establish causal effects.")
    st.markdown("[Inside Airbnb](https://insideairbnb.com/) · [Project repository](https://github.com/varunavy/data230-london-airbnb)")
    with st.expander("Data provenance"):
        manifest=Path(__file__).parent/"data"/"provenance.json"
        if manifest.exists():
            info=json.loads(manifest.read_text())
            st.caption(f"Dashboard extract: {info['rows']:,} rows, {len(info['columns'])} columns. "
                       "Listing IDs, target and host IDs were matched to the uploaded June source before development.")
            st.code(json.dumps(info,indent=2),language="json")

st.divider()
st.caption("London Airbnb · Group 5 · June 2026 snapshot · Descriptive patterns and reported ML evidence")
