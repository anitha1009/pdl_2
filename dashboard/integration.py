
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

MAIN_FILE = ROOT / "data" / "integrated_dataset.csv"
CLINICAL_FILE = ROOT / "haritha-clinical" / "outputs" / "clinical_risk_output.csv"
MULTI_FILE = ROOT / "haritha-clinical" / "outputs" / "multi_disease_analysis.csv"
SOCIAL_FILE = ROOT / "janani-ml" / "outputs" / "county_explanations.csv"
CONTRIBUTIONS_FILE = ROOT / "janani-ml" / "outputs" / "feature_contributions.csv"
PROFILES_FILE = ROOT / "janani-ml" / "outputs" / "cluster_profiles.csv"

OUTPUT_FILE = ROOT / "dashboard" / "integrated_communities.csv"
AUDIT_FILE = ROOT / "dashboard" / "integration_audit.txt"


def load_csv(path):
    """Load a CSV while preserving county IDs as text."""
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    return pd.read_csv(path, dtype={"community_id": "string"})


def normalise_ids(df, source_name):
    """Validate county IDs and pad confirmed numeric county codes."""
    df = df.copy()

    if "community_id" not in df.columns:
        raise ValueError(f"{source_name} has no community_id column.")

    ids = df["community_id"].str.strip()

    if ids.isna().any() or ids.eq("").any():
        raise ValueError(f"{source_name} contains missing county IDs.")

    if not ids.str.fullmatch(r"\d{1,5}").all():
        raise ValueError(f"{source_name} contains malformed county IDs.")

    df["community_id"] = ids.str.zfill(5)

    if df["community_id"].duplicated().any():
        duplicates = df.loc[
            df["community_id"].duplicated(keep=False), "community_id"
        ].unique().tolist()
        raise ValueError(f"{source_name} has duplicate IDs: {duplicates[:10]}")

    return df


def audit_source(name, df):
    return [
        f"{name}",
        f"Rows: {len(df)}",
        f"Columns: {len(df.columns)}",
        f"Unique county IDs: {df['community_id'].nunique()}",
        f"Missing values: {int(df.isna().sum().sum())}",
        "",
    ]


def integrate_communities():
    """Join existing community-level outputs and create an audit report."""

    sources = {
        "Main dataset": normalise_ids(load_csv(MAIN_FILE), "Main dataset"),
        "Clinical scores": normalise_ids(load_csv(CLINICAL_FILE), "Clinical scores"),
        "Multiple disease": normalise_ids(load_csv(MULTI_FILE), "Multiple disease"),
        "Social explanations": normalise_ids(load_csv(SOCIAL_FILE), "Social explanations"),
        "Feature contributions": normalise_ids(load_csv(CONTRIBUTIONS_FILE), "Feature contributions"),
    }

    main = sources["Main dataset"]

    audit = [
        "COMMUNITY DASHBOARD INTEGRATION AUDIT",
        "====================================",
        "",
    ]

    for name, df in sources.items():
        audit.extend(audit_source(name, df))

    audit.extend([
        "JOIN CHECKS",
        "-----------",
    ])

    for name, df in sources.items():
        if name == "Main dataset":
            continue

        missing = set(main["community_id"]) - set(df["community_id"])
        extra = set(df["community_id"]) - set(main["community_id"])

        audit.append(
            f"{name}: missing from source={len(missing)}, "
            f"extra outside main={len(extra)}"
        )

    # Keep the original county dataset as the left-hand base.
    result = main.copy()

    join_sources = [
        ("Clinical scores", sources["Clinical scores"]),
        ("Multiple disease", sources["Multiple disease"]),
        ("Social explanations", sources["Social explanations"]),
        ("Feature contributions", sources["Feature contributions"]),
    ]

    for name, source in join_sources:
        # Avoid duplicating county names and other columns already in main.
        if name == "Clinical scores":
            columns = [
                "community_id",
                "clinical_risk_score",
                "clinical_risk_category",
            ]
        elif name == "Multiple disease":
            columns = [
                "community_id",
                "high_prevalence_disease_count",
                "multiple_disease_burden",
            ]
        elif name == "Social explanations":
            columns = [
                "community_id",
                "cluster",
                "silhouette_score",
                "strongest_support",
                "strongest_opposition",
                "squared_distance_gap",
                "negative_silhouette",
            ]
        else:
            columns = [
                column for column in source.columns
                if column != "community_id"
            ] + ["community_id"]

        result = result.merge(
            source[columns],
            on="community_id",
            how="left",
            validate="one_to_one",
            indicator=True,
        )

        unmatched = int((result["_merge"] != "both").sum())
        audit.append(f"After {name} join: {len(result)} rows; unmatched={unmatched}")

        result = result.drop(columns="_merge")

    # Attach cluster averages using a many-to-one cluster join.
    profiles = load_csv(PROFILES_FILE)

    if profiles["cluster"].duplicated().any():
        raise ValueError("Cluster profiles contain duplicate cluster IDs.")

    result = result.merge(
        profiles,
        on="cluster",
        how="left",
        validate="many_to_one",
        suffixes=("", "_profile"),
    )

    audit.extend([
        "",
        "FINAL CHECKS",
        "------------",
        f"Final rows: {len(result)}",
        f"Unique county IDs: {result['community_id'].nunique()}",
        f"Missing clinical categories: {int(result['clinical_risk_category'].isna().sum())}",
        f"Missing social profiles: {int(result['cluster'].isna().sum())}",
        f"Negative silhouette counties: {int(result['negative_silhouette'].fillna(False).sum())}",
    ])

    # Do not invent a risk score for counties with incomplete classifications.
    result["social_profile"] = result["cluster"].map({
        0: "Higher social barriers",
        1: "Lower social barriers",
    })

    result["needs_data_review"] = (
        result["clinical_risk_category"].isna()
        | result["social_profile"].isna()
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT_FILE, index=False)

    AUDIT_FILE.write_text("\n".join(audit), encoding="utf-8")

    print("\nIntegration completed.")
    print("Rows:", len(result))
    print("Unique county IDs:", result["community_id"].nunique())
    print("Needs data review:", int(result["needs_data_review"].sum()))
    print("Integrated file:", OUTPUT_FILE)
    print("Audit file:", AUDIT_FILE)


if __name__ == "__main__":
    integrate_communities()
