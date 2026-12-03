from pathlib import Path
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

BASE = Path(__file__).parent
DATA = BASE / "data"

st.set_page_config(
    page_title="Retail Data Pipeline Monitor",
    page_icon="🛠️",
    layout="wide",
)

@st.cache_data
def load_csv(name):
    path = DATA / name
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

quality = load_csv("data_quality_report.csv")
cleaning = load_csv("cleaning_summary.csv")
duplicates = load_csv("duplicate_review.csv")
quarantine = load_csv("retail_quarantine.csv")

def metric_from(frame, key_col, value_col, key):
    if frame.empty:
        return None
    rows = frame.loc[frame[key_col].astype(str) == key, value_col]
    return int(rows.iloc[0]) if not rows.empty else None

source_rows = metric_from(cleaning, "metric", "count", "source_rows")
accepted_rows = metric_from(cleaning, "metric", "count", "accepted_rows")
quarantined_rows = metric_from(cleaning, "metric", "count", "quarantined_rows")
deduplicated_rows = len(duplicates)  # candidates held for review
duplicate_candidates = deduplicated_rows
dedup_output_rows = 536641  # verified by counting rows in uploaded deduplicated CSV

st.title("Retail Data Pipeline Monitor")
st.caption("A snapshot of the retail ETL pipeline's data-quality and processing outputs.")

st.info(
    "Snapshot dashboard: metrics are read from the project's exported CSV reports. "
    "This is not a live PostgreSQL monitor; no database credentials or live connection are used."
)

st.header("1. Pipeline overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Source records", f"{source_rows:,}" if source_rows is not None else "—")
c2.metric("Accepted after cleaning", f"{accepted_rows:,}" if accepted_rows is not None else "—")
c3.metric("Quarantined records", f"{quarantined_rows:,}" if quarantined_rows is not None else "—")
c4.metric("Deduplicated output", f"{dedup_output_rows:,}")

st.subheader("Processing stages")
stage_data = pd.DataFrame({
    "Stage": ["Source", "Accepted by cleaning", "Deduplicated output", "Quarantine"],
    "Records": [source_rows, accepted_rows, dedup_output_rows, quarantined_rows],
})
stage_data = stage_data.dropna()
chart_data = selected.copy()
chart_data["Records"] = pd.to_numeric(
    chart_data["Records"], errors="coerce"
)

if (chart_data["Records"] < 0).any():
    st.error("Neigative values found in record counts. Please check the source data.")
else:
    fig, ax = plt.subplots(figsize=(12, 5))

    ax.bar(chart_data["Check"], chart_data["Records"])

    ax.set_ylim(bottom=0)
    ax.set_ylabel("Number of Records")
    ax.set_title("Data Quality Issues")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)
    x=alt.X("Check:N", sort="-y", axis=alt.Axis(labelAngle=-45)),
    y=alt.Y(
        "Records:Q",
        scale=alt.Scale(domainMin=0),
        axis=alt.Axis(format=",")
    ),
    tooltip=["Check", alt.Tooltip("Records:Q", format=",")]
).properties(
    height=400,
    title="Data Quality Issues"
)

st.altair_chart(quality_chart, use_container_width=True)
st.caption(
    "Accepted-after-cleaning and deduplicated-output are different stages. "
    "Duplicate candidates are retained separately for review rather than automatically labelled erroneous."
)

st.divider()
st.header("2. Data-quality monitoring")
if not quality.empty:
    display_names = {
        "exact_duplicate_rows": "Exact duplicate candidates",
        "missing_customer_ids": "Missing customer IDs",
        "negative_quantities": "Negative quantities",
        "zero_prices": "Zero unit prices",
        "negative_prices": "Negative unit prices",
        "cancellation_invoice_rows": "Cancellation invoice rows",
    }
    selected = quality[quality["quality_check"].isin(display_names)].copy()
    selected["Check"] = selected["quality_check"].map(display_names)
    selected = selected.rename(columns={"count": "Records", "percentage_of_rows": "% of source"})
    st.bar_chart(selected.set_index("Check")["Records"], use_container_width=True)
    st.dataframe(
        selected[["Check", "Records", "% of source"]].sort_values("Records", ascending=False),
        hide_index=True,
        use_container_width=True,
    )
else:
    st.warning("data_quality_report.csv is missing.")

st.subheader("Quarantine details")
if not quarantine.empty:
    st.write(f"{len(quarantine):,} records are present in the quarantine export.")
    st.dataframe(
        quarantine[["SourceRowNumber", "InvoiceNo", "StockCode", "UnitPrice", "QuarantineReason"]],
        hide_index=True,
        use_container_width=True,
    )
else:
    st.write("No quarantine export is available.")

st.subheader("Duplicate review queue")
if not duplicates.empty:
    st.write(
        f"{len(duplicates):,} duplicate candidates are held for review. "
        "An exact match is a review candidate, not proof that a business transaction is erroneous."
    )
    st.dataframe(duplicates.head(20), hide_index=True, use_container_width=True)
    st.caption("Showing the first 20 rows of the review export.")
else:
    st.write("No duplicate-review export is available.")

st.divider()
st.header("3. Warehouse design")
st.write(
    "The SQL project defines a PostgreSQL star-schema warehouse with the following tables:"
)
st.table(pd.DataFrame({
    "Table": ["dim_product", "dim_customer", "dim_date", "fact_retail_transactions"],
    "Purpose": [
        "Product attributes",
        "Customer and country attributes",
        "Calendar attributes",
        "Retail transaction facts and dimension keys",
    ],
}))
st.warning(
    "Live table row counts are not displayed because this deployment package does not include "
    "a database connection or a saved warehouse row-count snapshot."
)

st.divider()
st.header("4. Validation coverage")
st.write(
    "The uploaded test file defines 12 PostgreSQL-backed test functions covering raw/fact row counts, "
    "source-row uniqueness, missing-customer handling, load fingerprint metadata, dimension-key integrity, "
    "raw-to-fact reconciliation and monthly aggregation."
)
st.caption(
    "The ZIP's README reports 9 tests passed locally, while the current test file defines 12. "
    "The dashboard does not claim a current passing run because no test-result artifact was included."
)

st.divider()
st.caption("Built with Streamlit and pandas • Uses exported project reports • No credentials required")
