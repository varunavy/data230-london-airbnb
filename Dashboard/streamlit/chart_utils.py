"""Light-blue fills, thin black benchmarks and labels clear of line work."""
import plotly.graph_objects as go

DATA_BLUE = "#B8DDF2"
SELECTED_TEAL = "#167C80"
HOST_ORANGE = "#B87426"
REFERENCE_COLOR = "#000000"
TREND_COLOR = "#426E8D"
TEXT = "#243C51"
BACKGROUND = "#F7F9FC"
PLOT_CONFIG = {"displayModeBar": False, "scrollZoom": False, "displaylogo": False}


def chart_style(fig, height=430):
    fig.update_layout(template="plotly_white",height=height,
                      margin=dict(l=10,r=84,t=26,b=48),
                      font=dict(family="Arial",size=14,color=TEXT),
                      paper_bgcolor=BACKGROUND,plot_bgcolor=BACKGROUND,showlegend=False)
    fig.update_xaxes(showgrid=True,gridcolor="#E4EAF0",zeroline=False)
    fig.update_yaxes(showgrid=False,zeroline=False,automargin=True)
    return fig


def add_reference(fig, value, orientation="v", label=None):
    """Thin black reference over a pale fill, with value labels in another layer."""
    kw=dict(line_dash="dash",line_color=REFERENCE_COLOR,line_width=1,layer="above")
    if orientation=="v":fig.add_vline(x=value,**kw)
    else:fig.add_hline(y=value,**kw)
    if label:
        fig.add_annotation(x=0,y=1.10,xref="paper",yref="paper",text=label,
                           xanchor="left",yanchor="bottom",showarrow=False,
                           font=dict(size=12,color=REFERENCE_COLOR),bgcolor=BACKGROUND,borderpad=2)
    return fig


def add_right_labels(fig, categories, labels):
    """Fixed column outside the plot; neither references nor error bars reach it."""
    for category,label in zip(categories,labels):
        fig.add_annotation(x=1.025,y=str(category),xref="paper",yref="y",
                           text=str(label),showarrow=False,xanchor="left",yanchor="bottom",yshift=8,
                           bgcolor=BACKGROUND,borderpad=3,font=dict(size=13,color=TEXT))
    return fig


def rate_chart(table, group, baseline, color=DATA_BLUE, height=430):
    t=table.iloc[::-1].copy()
    fig=go.Figure(go.Bar(x=t.rate,y=t[group].astype(str),orientation="h",marker_color=color,
                        customdata=t[["listings","low","high"]].to_numpy(),
                        hovertemplate="%{y}<br>Top-rated: %{x:.1f}%<br>Listings: %{customdata[0]:,.0f}"
                        "<br>95% interval: %{customdata[1]:.1f}–%{customdata[2]:.1f}%<extra></extra>"))
    add_reference(fig,baseline)
    fig.update_xaxes(title="Top-rated listings (%)",range=[0,100])
    fig.update_yaxes(title=None,categoryorder="array",categoryarray=t[group].astype(str).tolist())
    chart_style(fig,height)
    add_right_labels(fig,t[group],[f"{x:.1f}%" for x in t.rate])
    return fig


def importance_chart(frame,label,value,style=chart_style,color_by_role=False):
    frame=frame.sort_values(value).copy()
    roles_text={"Host can change":"host can review","Fixed or hard to change":"context","Control":"control"}
    frame["display_label"]=frame[label].astype(str)
    if color_by_role:
        frame["display_label"]=frame["display_label"]+" · "+frame.role.map(roles_text)
    fig=go.Figure()
    roles=list(frame.role.unique()) if color_by_role else [None]
    for role in roles:
        t=frame.loc[frame.role.eq(role)] if role else frame
        fig.add_trace(go.Bar(x=t[value],y=t.display_label,orientation="h",name=role or "Feature group",
                     marker=dict(color=DATA_BLUE,line=dict(color="#8DBBD6",width=0.7)),
                     error_x=dict(type="data",array=t.sd,visible=True,color="#000000",thickness=1,width=3),
                     customdata=t.sd,
                     hovertemplate="%{y}<br>Validation R² drop: %{x:.4f}<br>SD across shuffles: %{customdata:.4f}<extra>%{fullData.name}</extra>"))
    fig.update_yaxes(categoryorder="array",categoryarray=frame.display_label.tolist())
    fig.update_xaxes(title="Drop in validation R² after shuffling",range=[0,float((frame[value]+frame.sd).max())*1.12])
    style(fig,480 if len(frame)>6 else 350)
    add_right_labels(fig,frame.display_label,[f"{x:.3f}" for x in frame[value]])
    fig.update_layout(showlegend=False,margin=dict(b=48))
    return fig


def decile_chart(table,test_share,style=chart_style):
    fig=go.Figure(go.Bar(x=table.decile,y=table.top_pct,marker_color=DATA_BLUE,
                  customdata=table[["n","pred","act"]].to_numpy(),
                  hovertemplate="Predicted-rating decile %{x}<br>Actually top-rated: %{y:.1f}%<br>Listings: %{customdata[0]:,.0f}"
                  "<br>Mean prediction: %{customdata[1]:.3f}<br>Mean actual rating: %{customdata[2]:.3f}<extra></extra>"))
    add_reference(fig,test_share,"h")
    # Lift nearby labels above the benchmark, not onto it. Keep exact values in text.
    for row in table.itertuples():
        label_y=row.top_pct+2.5
        if abs(row.top_pct-test_share)<8:
            label_y=max(label_y,test_share+3.5)
        fig.add_annotation(x=row.decile,y=label_y,xref="x",yref="y",text=f"{row.top_pct:.1f}%",
                           showarrow=False,yanchor="bottom",xanchor="center",
                           bgcolor=BACKGROUND,borderpad=3,font=dict(size=13,color=TEXT))
    fig.update_xaxes(title="Predicted-rating decile · 1 = lowest, 10 = highest",dtick=1)
    fig.update_yaxes(title="Actually top-rated (%)",range=[0,103])
    return style(fig)
