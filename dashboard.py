import streamlit as st
import pandas as pd
import plotly.express as px
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "output"

st.set_page_config(
    page_title="Marketplace Seller Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fc;
    color: #172033;
}
[data-testid="stSidebar"] {
    background-color: #14213d;
}
[data-testid="stSidebar"] * {
    color: white;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border: 1px solid #dce3ed;
    border-radius: 12px;
    box-shadow: 0 3px 10px #00000008;
}
[data-testid="stMetricLabel"] {
    color: #526078;
}
[data-testid="stMetricValue"] {
    color: #14213d;
}
h1, h2, h3 {
    color: #14213d;
}
.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

COLORS = {
    "PLATINUM": "#64748b",
    "GOLD": "#eab308",
    "SILVER": "#94a3b8",
    "WATCH": "#ef4444"
}

def read_report(filename):
    path = OUTPUT / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()

def find_column(df, *names):
    return next((name for name in names if name in df.columns), None)

def numeric(df, column):
    if column is None:
        return pd.Series(0.0, index=df.index)
    return pd.to_numeric(df[column], errors="coerce").fillna(0)

def money(value):
    return f"₹{value:,.2f}"

def chart(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        margin=dict(l=20, r=20, t=50, b=20),
        font=dict(color="#172033")
    )
    st.plotly_chart(fig, use_container_width=True)

def download_report(filename):
    path = OUTPUT / filename
    if path.exists():
        st.download_button(
            label=f"Download {filename}",
            data=path.read_bytes(),
            file_name=filename,
            mime="text/csv",
            key=f"download_{filename}"
        )

with st.sidebar:
    st.title("SELLER ANALYTICS")
    st.caption("T092-PS-053")
    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Seller Performance",
            "Penalty Analysis",
            "State Transitions",
            "Input Data",
            "Download Reports",
            "About Project"
        ]
    )

    st.divider()

    if st.button("Run Seller Engine"):
        with st.spinner("Processing marketplace data..."):
            result = subprocess.run(
                [sys.executable, str(BASE / "src" / "main.py")],
                cwd=BASE,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

        st.session_state["engine_log"] = (
            result.stdout + "\n" + result.stderr
        )

        if result.returncode == 0:
            st.success("Engine executed successfully!")
        else:
            st.error("Engine execution failed.")

    st.caption("Developed by")
    st.write("Srusti Suresh Kulkarni")
    st.write("Syed Afrid")

scores = read_report("scorecards.csv")
penalties = read_report("penalty_ledger.csv")
states = read_report("state_transitions.csv")

st.title("Marketplace Seller Performance Engine")
st.caption("Performance Intelligence | Penalty Management | Seller Lifecycle")

if "engine_log" in st.session_state:
    with st.expander("Engine Execution Log"):
        st.code(st.session_state["engine_log"])

if scores.empty:
    st.warning("No scorecard data found. Click Run Seller Engine.")
    st.stop()

tier_col = find_column(
    scores, "tier", "performance_tier", "assigned_tier", "current_tier"
)

gmv_col = find_column(
    scores, "week_gmv", "weekly_gmv", "gmv"
)

penalty_col = find_column(
    scores, "week_penalty_levied", "weekly_penalty", "penalty"
)

state_col = find_column(
    scores, "state", "seller_state", "current_state"
)

scores["week_no"] = pd.to_numeric(
    scores["week_no"], errors="coerce"
)

weeks = sorted(scores["week_no"].dropna().unique().tolist())
sellers = sorted(scores["seller_id"].dropna().unique().tolist())

if page == "Overview":

    st.header("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Sellers", len(sellers))
    c2.metric("Review Weeks", len(weeks))
    c3.metric("Scorecards", len(scores))
    c4.metric("Total Weekly Penalties", money(numeric(scores, penalty_col).sum()))

    st.divider()

    selected_week = st.selectbox(
        "Select Review Week",
        weeks,
        index=len(weeks)-1,
        format_func=lambda x: f"Week {int(x)}"
    )

    weekly = scores[scores["week_no"] == selected_week]

    a, b = st.columns(2)

    with a:
        st.subheader("Performance Tier Distribution")

        if tier_col:
            counts = weekly[tier_col].value_counts().reset_index()
            counts.columns = ["Tier", "Sellers"]

            fig = px.pie(
                counts,
                names="Tier",
                values="Sellers",
                hole=0.5,
                color="Tier",
                color_discrete_map=COLORS
            )
            chart(fig)
        else:
            st.info("Tier column not detected.")

    with b:
        st.subheader("Weekly Penalty Trend")

        if penalty_col:
            trend = scores.copy()
            trend[penalty_col] = numeric(trend, penalty_col)

            trend = trend.groupby(
                "week_no", as_index=False
            )[penalty_col].sum()

            fig = px.line(
                trend,
                x="week_no",
                y=penalty_col,
                markers=True,
                labels={
                    "week_no": "Week",
                    penalty_col: "Penalty (INR)"
                }
            )
            chart(fig)

    st.subheader("Weekly GMV and Penalties")

    if gmv_col and penalty_col:
        trend = scores.copy()
        trend[gmv_col] = numeric(trend, gmv_col)
        trend[penalty_col] = numeric(trend, penalty_col)

        trend = trend.groupby(
            "week_no", as_index=False
        )[[gmv_col, penalty_col]].sum()

        a, b = st.columns(2)

        with a:
            chart(px.bar(
                trend,
                x="week_no",
                y=gmv_col,
                title="Weekly Gross Merchandise Value",
                labels={gmv_col: "GMV (INR)", "week_no": "Week"}
            ))

        with b:
            chart(px.bar(
                trend,
                x="week_no",
                y=penalty_col,
                title="Weekly Penalties",
                labels={penalty_col: "Penalty (INR)", "week_no": "Week"},
                color_discrete_sequence=["#ef4444"]
            ))

    st.subheader("Weekly Seller Scorecards")
    st.dataframe(weekly, use_container_width=True, hide_index=True)

elif page == "Seller Performance":

    st.header("Individual Seller Performance")

    seller = st.selectbox("Select Seller", sellers)

    history = scores[
        scores["seller_id"] == seller
    ].sort_values("week_no")

    week = st.selectbox(
        "Select Week",
        history["week_no"].tolist(),
        format_func=lambda x: f"Week {int(x)}"
    )

    selected = history[history["week_no"] == week]
    row = selected.iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Seller", seller)
    c2.metric("Performance Tier", str(row[tier_col]) if tier_col else "N/A")
    c3.metric("Weekly GMV", money(numeric(selected, gmv_col).sum()))
    c4.metric("Weekly Penalty", money(numeric(selected, penalty_col).sum()))

    if state_col:
        st.info(f"Seller State: {row[state_col]}")

    st.subheader("Performance Metrics")

    metrics = []

    for col in history.columns:
        name = col.lower()

        if any(word in name for word in [
            "lsr", "scr", "rating", "return_rate",
            "response", "late_shipment_rate",
            "cancellation_rate"
        ]):
            values = pd.to_numeric(history[col], errors="coerce")

            if values.notna().any():
                metrics.append(col)

    for col in metrics:
        graph = history.copy()
        graph[col] = pd.to_numeric(graph[col], errors="coerce")

        fig = px.line(
            graph,
            x="week_no",
            y=col,
            markers=True,
            title=col.replace("_", " ").title(),
            labels={"week_no": "Review Week"}
        )
        chart(fig)

    st.subheader("Complete Seller History")
    st.dataframe(history, use_container_width=True, hide_index=True)

elif page == "Penalty Analysis":

    st.header("Penalty and Appeal Analysis")

    seller = st.selectbox(
        "Select Seller",
        sellers,
        index=sellers.index("SEL-025") if "SEL-025" in sellers else 0
    )

    week = st.selectbox(
        "Select Week",
        weeks,
        index=weeks.index(6) if 6 in weeks else 0,
        format_func=lambda x: f"Week {int(x)}"
    )

    selected = scores[
        (scores["seller_id"] == seller) &
        (scores["week_no"] == week)
    ]

    gmv = numeric(selected, gmv_col).sum()
    levied = numeric(selected, penalty_col).sum()
    cap = min(5000, gmv * 0.05)

    c1, c2, c3 = st.columns(3)

    c1.metric("Weekly GMV", money(gmv))
    c2.metric("Ordinary Penalty Cap", money(cap))
    c3.metric("Weekly Penalty Levied", money(levied))

    st.caption("Confirmed counterfeit penalties are exempt from the ordinary cap.")

    if cap > 0:
        utilization = levied / cap
        st.progress(min(max(float(utilization), 0.0), 1.0))
        st.write(f"Penalty-to-cap ratio: {utilization * 100:.1f}%")

    if seller == "SEL-025" and week == 6 and abs(levied - 3000) < 0.01:
        st.success("Sample penalty cap scenario verified: ₹3,000")

    if not penalties.empty:

        ledger = penalties.copy()

        if "week_no" in ledger.columns:
            ledger["week_no"] = pd.to_numeric(
                ledger["week_no"], errors="coerce"
            )

        filtered = ledger[
            (ledger["seller_id"] == seller) &
            (ledger["week_no"] == week)
        ]

        st.subheader("Penalty Breakdown")

        if not filtered.empty and "penalty_type" in filtered.columns:

            counts = filtered["penalty_type"].value_counts().reset_index()
            counts.columns = ["Violation", "Count"]

            chart(px.bar(
                counts,
                x="Violation",
                y="Count",
                color="Violation"
            ))

        st.subheader("Penalty Ledger")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

        st.subheader("Overall Appeal and Penalty Status")

        if "status" in ledger.columns:
            counts = ledger["status"].value_counts().reset_index()
            counts.columns = ["Status", "Count"]

            chart(px.pie(
                counts,
                names="Status",
                values="Count",
                hole=0.45
            ))

elif page == "State Transitions":

    st.header("Seller Lifecycle Management")

    st.markdown(
        "**ACTIVE → SUSPENDED → PROBATION → ACTIVE**"
    )

    st.caption(
        "A qualifying second suspension within six months can lead to termination."
    )

    if states.empty:
        st.info("No state transitions recorded.")

    else:
        c1, c2, c3 = st.columns(3)

        c1.metric("Total Transitions", len(states))

        c2.metric(
            "Suspension Events",
            int((states["to_state"] == "SUSPENDED").sum())
        )

        c3.metric(
            "Termination Events",
            int((states["to_state"] == "TERMINATED").sum())
        )

        counts = states["to_state"].value_counts().reset_index()
        counts.columns = ["State", "Transitions"]

        chart(px.bar(
            counts,
            x="State",
            y="Transitions",
            color="State",
            title="Seller State Transition Distribution"
        ))

        selected_seller = st.selectbox(
            "Filter Seller",
            ["All Sellers"] + sellers
        )

        filtered = states

        if selected_seller != "All Sellers":
            filtered = states[
                states["seller_id"] == selected_seller
            ]

        st.subheader("State Transition History")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

elif page == "Input Data":

    st.header("Marketplace Input Data")

    st.write("View the original CSV input files used by the Python engine.")

    files = sorted((BASE / "data").glob("*.csv"))

    if files:
        selected_file = st.selectbox(
            "Select Input File",
            files,
            format_func=lambda x: x.name
        )

        data = pd.read_csv(selected_file)

        c1, c2 = st.columns(2)
        c1.metric("Total Records", len(data))
        c2.metric("Columns", len(data.columns))

        st.dataframe(data, use_container_width=True, hide_index=True)

elif page == "Download Reports":

    st.header("Export Generated Reports")

    for filename in [
        "scorecards.csv",
        "penalty_ledger.csv",
        "state_transitions.csv"
    ]:

        st.subheader(filename)

        data = read_report(filename)

        st.caption(f"Total records: {len(data)}")
        st.dataframe(data.head(20), use_container_width=True, hide_index=True)

        download_report(filename)

        st.divider()

elif page == "About Project":

    st.header("Project Information")

    st.markdown("""
    ### Marketplace Seller Rating and Penalty Engine

    **Project ID:** T092-PS-053

    **Team Members**

    - Srusti Suresh Kulkarni - 1AT24CG085
    - Syed Afrid - 1AT24CG086

    ### Objective

    Automate marketplace seller performance evaluation,
    performance tier assignment, financial penalties,
    appeal processing and seller lifecycle management.

    ### Technologies

    - Python
    - Streamlit
    - Pandas
    - Plotly
    - CSV
    - Pytest
    - GitHub

    ### Architecture

    Input CSV Files → Python Engine → Output CSV Files → Dashboard

    ### Validation

    The core engine previously passed 14 automated tests.
    The dashboard is an additional visualization layer.
    """)

    if st.button("Run Automated Tests"):
        with st.spinner("Running tests..."):
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-v"],
                cwd=BASE,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

        st.code(result.stdout + result.stderr)

        if result.returncode == 0:
            st.success("All executed tests passed.")
        else:
            st.error("One or more tests failed.")

st.divider()
st.caption("T092-PS-053 | Marketplace Seller Analytics | Capstone Project 2026")
