import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="CoastGuard Local", page_icon="🌊", layout="wide")

REQUIRED = ["record_id","coastal_zone","observation_date","shoreline_change_m_year","shoreline_change_trend_score","tide_range_m","storm_exposure_score","wave_energy_score","satellite_change_confidence_score","beach_width_m","sediment_supply_score","sea_level_anomaly_mm","rainfall_30d_mm","infrastructure_exposure_score","road_distance_m","building_density_score","dune_protection_score","revetment_condition_score","monitoring_coverage_score","review_status"]
NUMERIC = [c for c in REQUIRED if c not in ["record_id","coastal_zone","observation_date","review_status"]]

def score_row(r):
    clip=lambda x: float(np.clip(pd.to_numeric(x,errors="coerce"),0,100))
    erosion=np.clip(abs(float(r.shoreline_change_m_year))/2.5*100,0,100)
    narrow=np.clip((50-float(r.beach_width_m))/50*100,0,100)
    low_sed=100-clip(r.sediment_supply_score)
    sea=np.clip((float(r.sea_level_anomaly_mm)+20)/40*100,0,100)
    rain=np.clip(float(r.rainfall_30d_mm)/300*100,0,100)
    raw=(.16*erosion+.12*clip(r.shoreline_change_trend_score)+.10*clip(r.storm_exposure_score)+.08*clip(r.wave_energy_score)+.07*clip(r.satellite_change_confidence_score)+.08*narrow+.06*low_sed+.06*sea+.10*clip(r.infrastructure_exposure_score)+.05*clip(r.building_density_score)+.04*(100-clip(r.dune_protection_score))+.03*(100-clip(r.revetment_condition_score))+.03*rain+.02*(100-clip(r.monitoring_coverage_score)))
    quality=.65+.35*(clip(r.satellite_change_confidence_score)/100)*(clip(r.monitoring_coverage_score)/100)
    return round(float(np.clip(raw*quality,0,100)),1)

def classify(s):
    return "Critical Review" if s>=80 else "High Review" if s>=65 else "Review" if s>=45 else "Monitor"

def explain(r):
    p=[]
    if abs(r.shoreline_change_m_year)>=1.5:p.append("Notable shoreline-retreat signal.")
    if r.shoreline_change_trend_score>=70:p.append("Shoreline trend signal is elevated.")
    if r.storm_exposure_score>=70:p.append("Storm exposure is elevated.")
    if r.wave_energy_score>=70:p.append("Wave-energy context is elevated.")
    if r.beach_width_m<30:p.append("Beach width is relatively limited.")
    if r.sediment_supply_score<40:p.append("Lower sediment-supply signal increases concern.")
    if r.infrastructure_exposure_score>=70:p.append("Infrastructure exposure is elevated.")
    if r.dune_protection_score<40:p.append("Natural dune protection is limited.")
    if r.revetment_condition_score<40:p.append("Revetment condition signal is weak.")
    if r.satellite_change_confidence_score<70:p.append("Satellite-change confidence limits interpretation.")
    if r.monitoring_coverage_score<70:p.append("Monitoring coverage limits confidence.")
    return " ".join(p) if p else "No major configured screening factor exceeded the review thresholds."

st.markdown("""<style>
.stApp{background:#f4f8fb;color:#162033}.block-container{max-width:1500px;padding-top:1.5rem}
section[data-testid="stSidebar"]{background:#fff;border-right:1px solid #dce5ed}
.hero{background:linear-gradient(135deg,#fff,#edf7fa,#e9f3f8);border:1px solid #d9e6ec;border-radius:24px;padding:30px 34px;margin-bottom:18px}
.hero h1{font-size:2.45rem;margin:0;color:#142238}.hero p{color:#596a7e}.pill{display:inline-block;background:#e7f3f6;color:#176277;border:1px solid #d3e7ec;border-radius:999px;padding:5px 10px;margin:10px 6px 0 0;font-size:.75rem;font-weight:700}
div[data-testid="stMetric"]{background:#fff;border:1px solid #e0e7ee;border-radius:15px;padding:14px}
</style>""",unsafe_allow_html=True)

if "registry" not in st.session_state:
    st.session_state.registry=pd.read_csv("data/synthetic_coastal_erosion_registry.csv")

with st.sidebar:
    st.markdown("## 🌊 CoastGuard Local")
    st.caption("Coastal erosion risk planning support")
    st.divider()
    st.markdown("""**100% LOCAL**  
**NO EXTERNAL APIs**  
**EXPLAINABLE**  
**HUMAN REVIEW**""")
    st.divider()
    upload=st.file_uploader("Upload authorized coastal CSV",type=["csv"])
    if upload is not None:
        try:
            candidate=pd.read_csv(upload)
            missing=[c for c in REQUIRED if c not in candidate.columns]
            if missing: st.error("Missing columns: "+", ".join(missing))
            elif candidate.empty: st.error("The CSV contains no records.")
            else:
                st.session_state.registry=candidate
                st.success(f"Validated {len(candidate)} records locally.")
        except Exception as e: st.error(f"CSV validation failed: {e}")
    st.caption("Synthetic or authorized records only.")

df=st.session_state.registry.copy()
for c in NUMERIC: df[c]=pd.to_numeric(df[c],errors="coerce")
df["observation_date"]=pd.to_datetime(df["observation_date"],errors="coerce")
df=df.dropna(subset=["record_id","coastal_zone"]).copy()
df["risk_score"]=df.apply(score_row,axis=1)
df["classification"]=df.risk_score.apply(classify)
df["explanation"]=df.apply(explain,axis=1)

st.markdown("""<div class="hero"><h1>🌊 CoastGuard Local</h1>
<p><b>Coastal Erosion Risk Planner</b> — screen locally supplied shoreline and coastal-infrastructure records for potential erosion-risk signals using shoreline change, tides, storms, wave energy, satellite observations, sediment context, and infrastructure exposure.</p>
<span class="pill">LOCAL-FIRST</span><span class="pill">NO EXTERNAL APIs</span><span class="pill">EXPLAINABLE</span><span class="pill">HUMAN REVIEW</span></div>""",unsafe_allow_html=True)
st.warning("Planning signals do not confirm erosion, predict a specific future event, establish engineering safety, determine property risk, or replace coastal professionals.")

a,b,c,d,e=st.columns(5)
a.metric("Coastal records",len(df)); b.metric("Zones",df.coastal_zone.nunique()); c.metric("Average score",f"{df.risk_score.mean():.1f}/100"); d.metric("High / Critical",int(df.classification.isin(["High Review","Critical Review"]).sum())); e.metric("Median shoreline change",f"{df.shoreline_change_m_year.median():.2f} m/yr")

t1,t2,t3,t4,t5=st.tabs(["Overview","Shoreline Trends","Exposure Matrix","Zone Planner","Registry & Export"])
with t1:
    l,r=st.columns([1.55,1])
    with l:
        fig=px.line(df.sort_values("observation_date"),x="observation_date",y="risk_score",color="coastal_zone",markers=True,title="Screening score over time")
        fig.update_layout(template="plotly_white",height=400); st.plotly_chart(fig,use_container_width=True)
    with r:
        q=df.classification.value_counts().reindex(["Monitor","Review","High Review","Critical Review"]).fillna(0).reset_index()
        q.columns=["Classification","Records"]
        fig=px.bar(q,x="Classification",y="Records",title="Planning-review distribution")
        fig.update_layout(template="plotly_white",height=400); st.plotly_chart(fig,use_container_width=True)
    st.subheader("Priority records")
    st.dataframe(df.sort_values("risk_score",ascending=False)[["record_id","coastal_zone","observation_date","shoreline_change_m_year","storm_exposure_score","infrastructure_exposure_score","risk_score","classification","explanation"]].head(15),use_container_width=True,hide_index=True)

with t2:
    metric=st.selectbox("Select shoreline indicator",["shoreline_change_m_year","shoreline_change_trend_score","beach_width_m","sea_level_anomaly_mm","satellite_change_confidence_score"])
    fig=px.line(df.sort_values("observation_date"),x="observation_date",y=metric,color="coastal_zone",markers=True,title=metric.replace("_"," ").title())
    fig.update_layout(template="plotly_white",height=420); st.plotly_chart(fig,use_container_width=True)
    l,r=st.columns(2)
    with l:
        fig=px.scatter(df,x="shoreline_change_m_year",y="storm_exposure_score",size="beach_width_m",color="classification",hover_name="coastal_zone",title="Shoreline change vs storm exposure")
        fig.update_layout(template="plotly_white",height=400); st.plotly_chart(fig,use_container_width=True)
    with r:
        fig=px.scatter(df,x="shoreline_change_m_year",y="infrastructure_exposure_score",size="building_density_score",color="classification",hover_name="record_id",title="Shoreline change vs infrastructure exposure")
        fig.update_layout(template="plotly_white",height=400); st.plotly_chart(fig,use_container_width=True)

with t3:
    cols=["shoreline_change_trend_score","storm_exposure_score","wave_energy_score","infrastructure_exposure_score","building_density_score","dune_protection_score","revetment_condition_score","monitoring_coverage_score"]
    heat=df.groupby("coastal_zone")[cols].mean().round(1)
    fig=px.imshow(heat,text_auto=True,aspect="auto",title="Average zone-level factor profile")
    fig.update_layout(template="plotly_white",height=450); st.plotly_chart(fig,use_container_width=True)
    selected=st.multiselect("Filter classifications",["Monitor","Review","High Review","Critical Review"],default=["Review","High Review","Critical Review"])
    st.dataframe(df[df.classification.isin(selected)][["record_id","coastal_zone","risk_score","classification","shoreline_change_m_year","storm_exposure_score","wave_energy_score","infrastructure_exposure_score","dune_protection_score","revetment_condition_score"]],use_container_width=True,hide_index=True)

with t4:
    zone=st.selectbox("Choose coastal zone",sorted(df.coastal_zone.unique()))
    z=df[df.coastal_zone==zone].sort_values("observation_date")
    a,b,c,d=st.columns(4); a.metric("Records",len(z)); b.metric("Average score",f"{z.risk_score.mean():.1f}"); c.metric("Peak score",f"{z.risk_score.max():.1f}"); d.metric("Latest shoreline change",f"{z.iloc[-1].shoreline_change_m_year:.2f} m/yr")
    fig=px.line(z,x="observation_date",y=["risk_score","storm_exposure_score","infrastructure_exposure_score"],markers=True,title=f"{zone} planning signals")
    fig.update_layout(template="plotly_white",height=430); st.plotly_chart(fig,use_container_width=True)
    st.dataframe(z[["record_id","observation_date","risk_score","classification","explanation"]],use_container_width=True,hide_index=True)

with t5:
    st.subheader("Current local registry")
    st.dataframe(df,use_container_width=True,hide_index=True)
    st.download_button("Download scored registry CSV",df.to_csv(index=False).encode("utf-8"),"coastal_erosion_scored_registry.csv","text/csv")
    st.download_button("Download current registry CSV",st.session_state.registry.to_csv(index=False).encode("utf-8"),"coastal_erosion_registry.csv","text/csv")

st.divider()
st.caption("CoastGuard Local • 100% local processing • No external APIs • Coastal erosion planning decision support")
