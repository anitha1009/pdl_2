"""Join genuine county aggregates; explicitly audit non-matches and missing values."""
import pandas as pd
from data_cleaning import BASE,CLEAN,SVI,DISEASES,AHRQ
def main():
    read=lambda name:pd.read_csv(CLEAN/(name+".csv"),dtype={"community_id":"string"})
    frames={name:read(name) for name in ["svi_2020","svi_2022","places","ahrq","usda"]}
    a,b,p,r,u=[frames[k] for k in frames]
    coverage=pd.DataFrame({"community_id":sorted(set().union(*[set(d.community_id) for d in frames.values()]))})
    for key,d in frames.items(): coverage["in_"+key]=coverage.community_id.isin(d.community_id)
    coverage=coverage.merge(r[["community_id","rucc_2013"]],on="community_id",how="left",validate="one_to_one")
    flags=["in_"+k for k in frames]
    coverage["all_sources_match"]=coverage[flags].all(axis=1)
    coverage["nonmetro_2013"]=coverage.rucc_2013.between(4,9)
    coverage["included"]=coverage.all_sources_match & coverage.nonmetro_2013
    coverage["reason"]=coverage.apply(lambda x: "included" if x.included else ("unmatched:"+",".join(k for k in frames if not x["in_"+k]) if not x.all_sources_match else ("rucc_missing" if pd.isna(x.rucc_2013) else "metro_county")),axis=1)
    coverage.to_csv(BASE/"join_audit.csv",index=False)
    # Include the broad rural-focused nonmetropolitan cohort (RUCC 4–9).
    ids=set(coverage.loc[coverage.included,"community_id"])
    r=r[r.community_id.isin(ids)].copy()
    r["rural_scope"]="nonmetropolitan_2013"
    r["most_rural_nonmetro"]=r.rucc_2013.isin([8,9])
    p=p[p.community_id.isin(ids)].copy()
    b=b[b.community_id.isin(ids)].copy()
    u=u[u.community_id.isin(ids)].copy()
    sdoh=b.merge(r,on="community_id",validate="one_to_one").merge(u,on="community_id",validate="one_to_one")
    sdoh["sdoh_data_level"]="community"
    sdoh["individual_verification"]="not_applicable"
    health=p.drop(columns=["places_state","places_county"]).merge(b[["community_id","state","county"]],on="community_id",validate="one_to_one")
    hist=pd.concat([a[a.community_id.isin(ids)],b],ignore_index=True).sort_values(["community_id","svi_year"])
    hist["source"]="CDC_ATSDR_SVI"
    hist["history_note"]="Historical release estimates; overlapping ACS windows, not confirmed deterioration."
    hist.to_csv(BASE/"sdoh_history.csv",index=False)
    # Compare raw percentages, not rank changes or assumed changes in food access.
    changes=b[["community_id","state","county",*SVI.values()]].merge(a[["community_id",*SVI.values()]],on="community_id",suffixes=("_2022","_2020"),validate="one_to_one")
    for col in SVI.values():
        changes[col+"_change_pp"]=(changes[col+"_2022"]-changes[col+"_2020"]).round(4)
    changes["comparison_note"]="Descriptive percentage-point differences; not significance-tested; no individual-level change."
    changes.to_csv(BASE/"sdoh_changes.csv",index=False)
    out=sdoh.merge(health.drop(columns=["county","state"]),on="community_id",validate="one_to_one")
    hcols=[name+"_age_adjusted_pct" for name in DISEASES.values()]
    scols=[*SVI.values(),"population_in_lila_tracts_pct","lacking_complete_plumbing_pct","primary_care_physicians_per_1000"]
    out["health_missing_fields"]=out[hcols].isna().sum(axis=1)
    out["sdoh_missing_fields"]=out[scols].isna().sum(axis=1)
    out["health_completeness_pct"]=(100*(1-out.health_missing_fields/len(hcols))).round(2)
    out["sdoh_completeness_pct"]=(100*(1-out.sdoh_missing_fields/len(scols))).round(2)
    out["record_type"]="original_government_estimates_and_derived_aggregates"
    out["is_individual_patient_record"]=False
    out["outcome_label_available"]=False
    for d,name in [(health,"community_health"),(sdoh,"community_sdoh"),(out,"integrated_dataset")]:
        d.sort_values("community_id").to_csv(BASE/(name+".csv"),index=False)
    quality=out[["community_id","state","county","health_missing_fields","sdoh_missing_fields","health_completeness_pct","sdoh_completeness_pct","places_measure_year","svi_year","ahrq_file_year","usda_atlas_release_year","individual_verification"]]
    quality.to_csv(BASE/"data_quality.csv",index=False)
    print(f"Integrated {len(out)} nonmetropolitan counties/county equivalents (RUCC 2013 codes 4–9).")
    print(f"Of these, {out.most_rural_nonmetro.sum()} have codes 8–9.")
    print(f"Missing all/any disease data: {out.health_missing_fields.eq(4).sum()}/{out.health_missing_fields.gt(0).sum()}.")
if __name__=="__main__":main()
