
import streamlit as st
import pandas as pd
from pathlib import Path

# ---------- PAGE SETTINGS ----------
st.set_page_config(
    page_title="Community Health & Social Barriers",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

DATA_PATH = Path(__file__).parent / "integrated_communities.csv"


# ---------- DESIGN ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F3F7F7;
    color: #102F3E;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.main-header {
    background: linear-gradient(110deg, #102F3E, #17665F);
    padding: 22px 28px;
    border-radius: 14px;
    margin-bottom: 18px;
    color: white;
}

.brand {
    font-size: 19px;
    font-weight: 800;
    letter-spacing: .3px;
}

.brand span {
    color: #73DCC6;
}

.main-header h1 {
    color: white;
    font-size: 32px;
    margin: 18px 0 5px 0;
    font-weight: 800;
}

.main-header p {
    color: #D5E8E5;
    font-size: 13px;
    margin: 0;
}

div[data-testid="stRadio"] > div {
    gap: 8px;
}

div[data-testid="stRadio"] label {
    background: white;
    border: 1px solid #DCE7E6;
    border-radius: 9px;
    padding: 9px 15px;
    font-size: 15px;
    font-weight: 700;
}

div[data-testid="stRadio"] label:has(input:checked) {
    background: #DDF3ED;
    border-color: #00776C;
    color: #00675E;
}

.kpi-card {
    background: white;
    padding: 18px 19px;
    border-radius: 12px;
    border: 1px solid #E2EAE9;
    box-shadow: 0 2px 8px rgba(16,47,62,.04);
    min-height: 105px;
}

.kpi-label {
    color: #718087;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .5px;
}

.kpi-value {
    color: #102F3E;
    font-size: 32px;
    font-weight: 800;
    margin-top: 7px;
}

.kpi-note {
    color: #879397;
    font-size: 10px;
    margin-top: 3px;
}

.panel {
    background: white;
    border: 1px solid #E2EAE9;
    border-radius: 13px;
    padding: 18px 20px;
    box-shadow: 0 2px 8px rgba(16,47,62,.035);
}

.section-heading {
    color: #102F3E;
    font-size: 21px;
    font-weight: 800;
    margin-bottom: 3px;
}

.small-note {
    color: #77868B;
    font-size: 11px;
}

h2, h3, h4 {
    color: #102F3E !important;
    font-weight: 800 !important;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E2EAE9;
    border-radius: 11px;
    padding: 13px;
}

.stButton button {
    background: #00776C;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
}

.stButton button:hover {
    background: #005F57;
    color: white;
    border: none;
}

.stCaption, [data-testid="stCaptionContainer"] {
    font-size: 13px;
}

[data-testid="stSelectbox"] label {
    font-size: 14px;
    font-weight: 700;
}

[data-testid="stDataFrame"] {
    font-size: 14px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    data = pd.read_csv(
        DATA_PATH,
        dtype={"community_id": str}
    )

    data["community_id"] = data["community_id"].str.zfill(5)

    return data


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Integrated data not found. "
        "Run: py -m dashboard.integration"
    )
    st.stop()


# ---------- FILTER OPTIONS ----------
states = ["All"] + sorted(
    df["state"].dropna().unique().tolist()
)

categories = ["All", "High", "Medium", "Low"]

profiles = [
    "All",
    "Higher social barriers",
    "Lower social barriers"
]


# ---------- FILTER RESET ----------
def reset_filters():
    st.session_state.state_filter = "All"
    st.session_state.clinical_filter = "All"
    st.session_state.social_filter = "All"


for key, default in [
    ("state_filter", "All"),
    ("clinical_filter", "All"),
    ("social_filter", "All")
]:
    if key not in st.session_state:
        st.session_state[key] = default

if st.session_state.state_filter not in states:
    st.session_state.state_filter = "All"


# ---------- BRAND HEADER ----------
st.markdown("""
<div class="main-header">
    <div class="brand">✚ <span>SDoH</span> Care Team</div>
    <h1>Community Health & Social Barriers</h1>
    <p>
        SDoH-driven community health assessment and intervention planning
    </p>
</div>
""", unsafe_allow_html=True)


# ---------- NAVIGATION ----------
page = st.radio(
    "Dashboard navigation",
    [
        "County overview",
        "Disease burden",
        "County explorer",
        "Priority matrix",
        "Integration checks"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

st.write("")


# ---------- FILTER BAR ----------
st.markdown("##### Community filters")

f1, f2, f3, f4 = st.columns([1.2, 1, 1.2, .8])

with f1:
    selected_state = st.selectbox(
        "State",
        states,
        key="state_filter"
    )

with f2:
    selected_clinical = st.selectbox(
        "Clinical burden",
        categories,
        key="clinical_filter"
    )

with f3:
    selected_social = st.selectbox(
        "Social profile",
        profiles,
        key="social_filter"
    )

with f4:
    st.write("")
    st.write("")
    st.button(
        "↺ Reset filters",
        on_click=reset_filters,
        use_container_width=True
    )


# ---------- APPLY FILTERS ----------
filtered = df.copy()

if selected_state != "All":
    filtered = filtered[
        filtered["state"] == selected_state
    ]

if selected_clinical != "All":
    filtered = filtered[
        filtered["clinical_risk_category"] == selected_clinical
    ]

if selected_social != "All":
    filtered = filtered[
        filtered["social_profile"] == selected_social
    ]

st.caption(
    f"Showing {len(filtered):,} of {len(df):,} counties "
    "in the selected view."
)


# ==================================================
# PAGE 1: COUNTY OVERVIEW
# ==================================================
if page == "County overview":

    st.markdown("### County overview")

    st.caption(
        "Social conditions and healthcare access "
        "across the counties in the study."
    )

    higher = int(
        (filtered["social_profile"] == "Higher social barriers").sum()
    )

    lower = int(
        (filtered["social_profile"] == "Lower social barriers").sum()
    )

    overlap = int(
        filtered["negative_silhouette"]
        .fillna(False)
        .astype(bool)
        .sum()
    )

    cards = [
        ("COUNTIES", f"{len(filtered):,}", "Counties in current view"),
        ("HIGHER BARRIERS", f"{higher:,}", "Higher-barrier profile"),
        ("LOWER BARRIERS", f"{lower:,}", "Lower-barrier profile"),
        ("POSSIBLE PROFILE OVERLAP", f"{overlap:,}", "Negative silhouette")
    ]

    cols = st.columns(4)

    for col, (label, value, note) in zip(cols, cards):

        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-note">{note}</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:

        st.markdown("### How county profiles differ")

        st.caption(
            "Average county percentages across the two "
            "original social profiles."
        )

        feature_labels = {
            "poverty_under_150_pct": "Below 150% of poverty level",
            "no_internet_pct": "No internet access",
            "no_high_school_diploma_pct": "No high school diploma",
            "uninsured_pct": "Uninsured",
            "unemployment_pct": "Unemployed"
        }

        available = [
            col for col in feature_labels
            if col in df.columns
        ]

        if available:

            chart_data = (
                df.groupby("social_profile")[available]
                .mean()
                .T
            )

            chart_data.index = [
                feature_labels[col]
                for col in chart_data.index
            ]

            chart_data = chart_data.rename(columns={
                "Higher social barriers": "Higher barriers",
                "Lower social barriers": "Lower barriers"
            })

            st.bar_chart(
                chart_data,
                horizontal=True
            )

            st.caption(
                "County averages describe local conditions. "
                "Each county has equal weight."
            )

        else:
            st.warning("Social indicator columns were not found.")

    with right:

        st.markdown("### Clinical burden")

        st.caption("Counties in the current filtered view.")

        category_counts = (
            filtered["clinical_risk_category"]
            .value_counts()
            .reindex(
                ["High", "Medium", "Low"],
                fill_value=0
            )
        )

        st.bar_chart(
            category_counts,
            horizontal=True
        )

        st.divider()

        st.markdown("### Social profiles")

        profile_counts = (
            filtered["social_profile"]
            .value_counts()
            .reindex(
                [
                    "Higher social barriers",
                    "Lower social barriers"
                ],
                fill_value=0
            )
        )

        profile_counts.index = [
            "Higher barriers",
            "Lower barriers"
        ]

        st.bar_chart(
            profile_counts,
            horizontal=True
        )

    st.write("")

    st.markdown("### County preview")

    preview_columns = [
        "community_id",
        "county",
        "state",
        "clinical_risk_score",
        "clinical_risk_category",
        "social_profile"
    ]

    st.dataframe(
        filtered[preview_columns].head(15),
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# PAGE 2: DISEASE BURDEN
# ==================================================
elif page == "Disease burden":

    st.markdown("### Disease burden")

    st.caption(
        "County-level mean age-adjusted prevalence by social profile. "
        "Each county has equal weight."
    )

    diseases = {
        "Diabetes": "diabetes_age_adjusted_pct",
        "Hypertension": "hypertension_age_adjusted_pct",
        "Coronary heart disease":
            "coronary_heart_disease_age_adjusted_pct",
        "COPD": "copd_age_adjusted_pct"
    }

    available = {
        name: column
        for name, column in diseases.items()
        if column in filtered.columns
    }

    if not available:
        st.error("Disease prevalence columns are unavailable.")
        st.stop()

    profiles_to_compare = [
        "Higher social barriers",
        "Lower social barriers"
    ]

    mean_data = {}
    count_rows = []
    difference_rows = []

    for disease, column in available.items():

        mean_data[disease] = {}

        for profile in profiles_to_compare:

            values = filtered.loc[
                filtered["social_profile"] == profile,
                column
            ].dropna()

            mean_data[disease][profile] = (
                values.mean() if len(values) else None
            )

            count_rows.append({
                "Disease": disease,
                "Social profile": profile,
                "Valid counties": len(values)
            })

        higher_value = mean_data[disease][
            "Higher social barriers"
        ]

        lower_value = mean_data[disease][
            "Lower social barriers"
        ]

        difference_rows.append({
            "Disease": disease,
            "Difference (percentage points)": (
                higher_value - lower_value
                if pd.notna(higher_value)
                and pd.notna(lower_value)
                else None
            )
        })

    st.markdown("#### Average disease prevalence")

    chart_data = pd.DataFrame(mean_data).T.rename(
        columns={
            "Higher social barriers": "Higher barriers",
            "Lower social barriers": "Lower barriers"
        }
    )

    st.bar_chart(
        chart_data,
        horizontal=True
    )

    st.caption(
        "Values are percentages. These are averages of available "
        "county estimates, not individual-level measurements."
    )

    st.write("")

    left, right = st.columns(2)

    with left:

        st.markdown("#### Valid county counts")

        st.dataframe(
            pd.DataFrame(count_rows),
            hide_index=True,
            use_container_width=True
        )

    with right:

        st.markdown("#### Difference between profiles")

        st.dataframe(
            pd.DataFrame(difference_rows).round(2),
            hide_index=True,
            use_container_width=True
        )

        st.caption(
            "Positive difference means higher average prevalence "
            "in the higher-barrier profile."
        )

    st.divider()

    st.markdown("#### Clinical risk category distribution")

    category_counts = (
        filtered["clinical_risk_category"]
        .value_counts()
        .reindex(
            ["High", "Medium", "Low"],
            fill_value=0
        )
    )

    st.bar_chart(
        category_counts,
        horizontal=True
    )

    missing_scores = int(
        filtered["clinical_risk_score"].isna().sum()
    )

    st.metric(
        "Counties missing clinical scores",
        missing_scores
    )

    st.caption(
        "Clinical risk score is a relative percentile-based index "
        "from 0 to 100. It is not disease prevalence or an "
        "individual probability."
    )

    st.divider()

    st.markdown("#### Multiple-disease burden indicator")

    if "multiple_disease_burden" in filtered.columns:

        multiple_count = int(
            filtered["multiple_disease_burden"]
            .fillna(False)
            .astype(bool)
            .sum()
        )

        st.metric(
            "Counties flagged for multiple elevated disease indicators",
            multiple_count
        )

        st.caption(
            "This flag refers to county-level indicators at or above "
            "the disease-specific 75th percentile. It does not mean "
            "that individual residents have multiple diseases."
        )

    else:
        st.warning("Multiple-disease indicator is unavailable.")


# ==================================================
# PAGE 3: COUNTY EXPLORER
# ==================================================
elif page == "County explorer":

    st.markdown("### County Explorer")

    st.caption(
        "Explore county-level disease burden and social conditions."
    )

    search = st.text_input(
        "Search county, state or five-digit county ID",
        placeholder="Example: Barbour or 01005"
    )

    results = filtered.copy()

    if search:

        term = search.strip().lower()

        results = results[
            results["county"].astype(str).str.lower().str.contains(
                term,
                na=False
            )
            |
            results["state"].astype(str).str.lower().str.contains(
                term,
                na=False
            )
            |
            results["community_id"].astype(str).str.contains(
                term,
                na=False
            )
        ]

    if results.empty:

        st.warning(
            "No matching counties found. Try another search."
        )

    else:

        selected_id = st.selectbox(
            "Select a county",
            results["community_id"].tolist(),
            format_func=lambda x: (
                f"{results.loc[results['community_id'] == x, 'county'].iloc[0]}, "
                f"{results.loc[results['community_id'] == x, 'state'].iloc[0]} "
                f"({x})"
            )
        )

        county_data = results[
            results["community_id"] == selected_id
        ].iloc[0]

        st.divider()

        st.markdown(
            f"## {county_data['county']}, {county_data['state']}"
        )

        st.caption(f"County ID: {selected_id}")

        # County indicators
        c1, c2, c3 = st.columns(3)

        score = county_data["clinical_risk_score"]

        c1.metric(
            "Clinical risk score",
            f"{score:.1f}" if pd.notna(score) else "Not available"
        )

        c2.metric(
            "Clinical category",
            str(county_data["clinical_risk_category"])
        )

        c3.metric(
            "Social profile",
            str(county_data["social_profile"])
        )

        st.divider()

        # Disease estimates
        st.markdown("### Disease prevalence")

        disease_columns = {
            "Diabetes": "diabetes_age_adjusted_pct",
            "Hypertension": "hypertension_age_adjusted_pct",
            "Heart disease": "coronary_heart_disease_age_adjusted_pct",
            "COPD": "copd_age_adjusted_pct"
        }

        disease_cols = st.columns(4)

        for col, (name, field) in zip(
            disease_cols,
            disease_columns.items()
        ):

            value = county_data.get(field)

            with col:

                if pd.notna(value):
                    st.metric(name, f"{value:.1f}%")
                else:
                    st.metric(name, "Unavailable")

        st.caption(
            "Age-adjusted county prevalence estimates. "
            "These are community-level estimates, not individual diagnoses."
        )

        st.divider()

        # Social conditions
        st.markdown("### Social conditions")

        social_columns = {
            "Poverty below 150%": "poverty_under_150_pct",
            "No internet access": "no_internet_pct",
            "No high school diploma": "no_high_school_diploma_pct",
            "Uninsured": "uninsured_pct",
            "Unemployment": "unemployment_pct",
            "Housing cost burden": "housing_cost_burden_pct",
            "No vehicle access": "no_vehicle_pct",
            "Crowded housing": "crowding_pct"
        }

        social_rows = []

        for name, field in social_columns.items():

            value = county_data.get(field)

            social_rows.append({
                "Social indicator": name,
                "County value": (
                    f"{value:.1f}%"
                    if pd.notna(value)
                    else "Unavailable"
                )
            })

        st.dataframe(
            pd.DataFrame(social_rows),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Social profile explanation
        st.markdown("### Social profile explanation")

        st.caption(
            "Factors that most strongly support or oppose "
            "the assigned social profile."
        )

        factor_labels = {
            "no_high_school_diploma_pct": "No high school diploma",
            "lacking_complete_plumbing_pct": "Lacking complete plumbing",
            "no_internet_pct": "No internet access",
            "poverty_under_150_pct": "Poverty below 150%",
            "uninsured_pct": "Uninsured",
            "unemployment_pct": "Unemployment",
            "housing_cost_burden_pct": "Housing cost burden",
            "no_vehicle_pct": "No vehicle access",
            "crowding_pct": "Crowded housing",
            "hospital_beds_per_1000": "Hospital beds per 1,000",
            "primary_care_physicians_per_1000":
                "Primary care physicians per 1,000",
            "population_in_lila_tracts_pct":
                "Population in low-income, low-access areas"
        }

        support = county_data.get(
            "strongest_support",
            "Unavailable"
        )

        opposition = county_data.get(
            "strongest_opposition",
            "Unavailable"
        )

        support_label = factor_labels.get(
            str(support),
            str(support)
        )

        opposition_label = factor_labels.get(
            str(opposition),
            str(opposition)
        )

        left, right = st.columns(2)

        with left:

            st.markdown("**Strongest supporting factor**")
            st.success(f"↑  {support_label}")

        with right:

            st.markdown("**Strongest opposing factor**")
            st.info(f"↓  {opposition_label}")

        if bool(county_data.get("negative_silhouette", False)):

            st.warning(
                "This county has a negative silhouette score. "
                "Its social profile may overlap with the other cluster."
            )

        if bool(county_data.get("needs_data_review", False)):

            st.warning(
                "Some data for this county needs review before planning."
            )

        st.caption(
            "These factors describe model patterns, not causes "
            "or guaranteed intervention outcomes."
        )


# ==================================================
# PAGE 4: PRIORITY MATRIX
# ==================================================
elif page == "Priority matrix":

    st.markdown("### Priority matrix")

    st.caption(
        "County counts across clinical burden categories "
        "and social profiles."
    )

    matrix = pd.crosstab(
        filtered["clinical_risk_category"],
        filtered["social_profile"]
    ).reindex(
        index=["High", "Medium", "Low"],
        columns=[
            "Higher social barriers",
            "Lower social barriers"
        ],
        fill_value=0
    )

    matrix.columns = [
        "Higher barriers",
        "Lower barriers"
    ]

    st.dataframe(
        matrix,
        use_container_width=True
    )

    st.markdown("#### Counties needing data review")

    if "needs_data_review" in filtered.columns:

        review_count = int(
            filtered["needs_data_review"]
            .fillna(False)
            .astype(bool)
            .sum()
        )

        st.metric(
            "Counties flagged for data review",
            review_count
        )

    else:
        st.info("No separate data-review flag is available.")

    st.caption(
        "These groups support community-level planning discussions. "
        "They do not automatically assign services or interventions."
    )


# ==================================================
# PAGE 5: INTEGRATION CHECKS
# ==================================================
elif page == "Integration checks":

    st.markdown("### Integration checks")

    st.caption(
        "Basic checks on the integrated county dataset."
    )

    total = len(df)

    unique_ids = df["community_id"].nunique()

    duplicate_ids = int(
        df["community_id"].duplicated().sum()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total rows",
        f"{total:,}"
    )

    c2.metric(
        "Unique county IDs",
        f"{unique_ids:,}"
    )

    c3.metric(
        "Duplicate county IDs",
        f"{duplicate_ids:,}"
    )

    st.markdown("#### Missing values in key fields")

    key_fields = [
        "community_id",
        "county",
        "state",
        "clinical_risk_score",
        "clinical_risk_category",
        "social_profile"
    ]

    missing = pd.DataFrame({
        "Field": key_fields,
        "Missing values": [
            int(df[col].isna().sum())
            for col in key_fields
        ]
    })

    st.dataframe(
        missing,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("#### Dataset information")

    st.write(f"Rows: {df.shape[0]:,}")
    st.write(f"Columns: {df.shape[1]:,}")


# ---------- FOOTER ----------
st.divider()

st.caption(
    "UC09 | RMK Group Hackathon 2026 | Community-level analysis "
    "| For planning and human review"
)
