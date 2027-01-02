"""Quality gates: preserve source values, identifiers, missingness and cohort definition."""
import pandas as pd
from data_cleaning import BASE,CLEAN,SVI,DISEASES
def main():
    read=lambda p:pd.read_csv(p,dtype={"community_id":"string"})
    d=read(BASE/"integrated_dataset.csv")
    health=read(BASE/"community_health.csv"); social=read(BASE/"community_sdoh.csv"); hist=read(BASE/"sdoh_history.csv"); changes=read(BASE/"sdoh_changes.csv"); audit=read(BASE/"join_audit.csv")
    assert len(d)>0 and d.community_id.is_unique and d.community_id.str.fullmatch(r"\d{5}").all()
    assert d.rucc_2013.between(4,9).all()
    assert set(d.community_id)==set(health.community_id)==set(social.community_id)==set(changes.community_id)==set(audit.loc[audit.included,"community_id"])
    assert len(hist)==2*len(d) and not hist.duplicated(["community_id","svi_year"]).any()
    assert hist.groupby("community_id").svi_year.apply(lambda s:set(s)=={2020,2022}).all()
    assert not d.is_individual_patient_record.any() and not d.outcome_label_available.any()
    assert d.svi_year.eq(2022).all() and d.places_release_year.eq(2023).all()
    for col in d.columns:
        if col.endswith(("_crude_pct","_age_adjusted_pct","_tracts_pct")) or col in SVI.values():
            assert d[col].dropna().between(0,100).all(),col
    assert d.svi_national_rank.dropna().between(0,1).all()
    p=read(CLEAN/"places.csv").set_index("community_id")
    matched=d.set_index("community_id")
    for disease in DISEASES.values():
        for suffix in ["crude_pct","age_adjusted_pct"]:
            col=disease+"_"+suffix
            pd.testing.assert_series_equal(matched[col].sort_index(),p.loc[matched.index,col].sort_index(),check_dtype=False)
    assert d.health_missing_fields.eq(d[[n+"_age_adjusted_pct" for n in DISEASES.values()]].isna().sum(axis=1)).all()
    assert d["sdoh_completeness_pct"].between(0,100).all()
    stats=f"PASS: {len(d):,} unique nonmetropolitan county records; {d.shape[1]} integrated columns.\n"
    stats+=f"States represented: {d.state.nunique()}. Rural subset (RUCC 8–9): {int(d.most_rural_nonmetro.sum()):,}.\n"
    stats+=f"History records: {len(hist):,}; all counties have 2020 and 2022 rows.\n"
    stats+=f"Counties with missing disease measure(s): {int(d.health_missing_fields.gt(0).sum())}.\nCounties with missing selected SDoH measure(s): {int(d.sdoh_missing_fields.gt(0).sum())}.\n"
    stats+="PASS: unique IDs, matched geography, valid ranges, source value preservation, and history linkage.\nNo synthetic patients, synthetic labels or fabricated replacement values. Missing cells remain missing.\n"
    (BASE/"validation_summary.txt").write_text(stats,encoding="utf-8")
    print(stats)
if __name__=="__main__":main()
