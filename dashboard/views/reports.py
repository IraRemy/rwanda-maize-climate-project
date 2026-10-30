"""
Reports & Downloads (government): PDF reports with the data behind them in CSV and Excel.
"""

import streamlit as st

from dashboard.components.controls import filters
from dashboard.services import analytics as an
from dashboard.services import data, model
from dashboard.services import reports as rp

TYPES = {
    "national": "National maize production report",
    "district": "District maize yield report",
    "climate": "Climate and maize yield report",
    "practices": "Farming practices report",
    "comparison": "District comparison report",
    "prediction": "Prediction report (from this session's predictions)",
}


def render():
    st.title("Reports & Downloads")
    st.caption("Each PDF contains the title, the filters, key indicators, charts, an interpretation, the "
               "data sources, method notes and the date it was generated.")
    df = data.integrated()
    kind = st.selectbox("Report", list(TYPES), format_func=TYPES.get)
    pdf, frame, name = None, None, kind

    with st.container(border=True):
        if kind in ("national", "climate", "practices"):
            years, seasons, _ = filters(df, f"report_{kind}", districts=False)
            frame = an.filtered(df, years, seasons)
            if st.button("Generate PDF", type="primary"):
                build = {"national": rp.national_report, "climate": rp.climate_report,
                         "practices": rp.practices_report}[kind]
                with st.spinner("Building the report..."):
                    pdf = build(df, years, seasons)
        elif kind == "district":
            district = st.selectbox("District", sorted(df["district"].unique()))
            frame, name = df[df["district"] == district], f"district_{district}"
            if st.button("Generate PDF", type="primary"):
                with st.spinner("Building the report..."):
                    pdf = rp.district_report(df, district)
        elif kind == "comparison":
            chosen = st.multiselect("Districts (2 to 8)", sorted(df["district"].unique()), max_selections=8,
                                    default=["Huye", "Nyagatare", "Musanze"])
            frame, name = df[df["district"].isin(chosen)], "district_comparison"
            if len(chosen) >= 2 and st.button("Generate PDF", type="primary"):
                with st.spinner("Building the report..."):
                    pdf = rp.comparison_report(df, chosen)
        else:
            history = st.session_state.get("prediction_history", [])
            if not history:
                st.info("No prediction in this session yet. Make one in the Maize Yield Predictor; its PDF "
                        "can also be downloaded there.")
                return
            from dashboard.views.predictor import report_record
            index = st.selectbox("Prediction", range(len(history)), format_func=lambda i: (
                f"{history[i]['time']} · {history[i]['district']} {history[i]['season']}{history[i]['year']} · "
                f"{history[i]['estimate']:,.0f} kg/ha"))
            pdf = rp.prediction_report(report_record(history[index]), model.info())

    if pdf:
        st.download_button("Download the PDF", pdf, file_name=f"{name}_report.pdf", mime="application/pdf",
                           type="primary", icon=":material/picture_as_pdf:")
    if frame is not None:
        a, b = st.columns(2)
        a.download_button("Data behind the report (CSV)", rp.to_csv(frame), file_name=f"{name}_data.csv",
                          mime="text/csv", width="stretch")
        b.download_button("Data behind the report (Excel)", rp.to_excel({"data": frame}),
                          file_name=f"{name}_data.xlsx", width="stretch")

    st.subheader("Project outputs")
    st.caption("Tables written by the pipeline (python main.py).")
    for name in ["model_comparison.csv", "panel_coefficients.csv", "rolling_check.csv",
                 "model_difference_bootstrap.csv", "district_holdout.csv"]:
        path = data.TABLE_DIR / name
        if path.exists():
            st.download_button(name, path.read_bytes(), file_name=name, mime="text/csv", key=f"out_{name}")
