"""Read the six original source files and create reproducible county extracts."""
from pathlib import Path
import hashlib
import pandas as pd
from openpyxl import load_workbook

BASE=Path(__file__).resolve().parent
RAW=BASE/"raw"/"us"
CLEAN=BASE/"cleaned"
FILES={
 "places":["CDC_PLACES_County_2023.csv","PLACES__County_Data_(GIS_Friendly_Format),_2023_release_20270102.csv"],
 "svi2020":["SVI_2020_US_COUNTY.csv","CDC_SVI_US_County_2020.csv"],
 "svi2022":["SVI_2022_US_COUNTY.csv","CDC_SVI_US_County_2022.csv"],
 "ahrq":["clh_2020_county_2_0.xlsx"],
 "codebook":["clh_2020_codebook_2_0.xlsx"],
 "usda":["FoodAccessResearchAtlasData2019.xlsx"]
}
DISEASES={"DIABETES":"diabetes","BPHIGH":"hypertension","CHD":"coronary_heart_disease","COPD":"copd"}
SVI={"POV150":"poverty_under_150_pct","UNEMP":"unemployment_pct","HBURD":"housing_cost_burden_pct",
     "CROWD":"crowding_pct","NOVEH":"no_vehicle_pct","UNINSUR":"uninsured_pct",
     "NOHSDP":"no_high_school_diploma_pct","NOINT":"no_internet_pct"}
AHRQ={"AHRF_USDA_RUCC_2013":"rucc_2013","ACS_PCT_HU_PLUMBING":"lacking_complete_plumbing_pct",
      "ACS_MEDIAN_AGE":"median_age_ahrq","AHRF_PHYS_PRIMARY_RATE":"primary_care_physicians_per_1000",
      "POS_TOT_RHC":"rural_health_clinic_count","AHRF_HOSP_BED_RATE":"hospital_beds_per_1000"}
def resolve(key):
    for name in FILES[key]:
        p=RAW/name
        if p.exists(): return p
    raise FileNotFoundError(f"Missing {key}: copy one of {FILES[key]} into {RAW}")
def numeric(x,lo=0,hi=None):
    v=pd.to_numeric(x.astype("string").str.replace(",","",regex=False).str.strip(),errors="coerce")
    return v.where(v.ge(lo)&(v.le(hi) if hi is not None else True))
def fips(series,width):
    v=series.astype("string").str.strip().str.replace(r"\.0$","",regex=True).str.zfill(width)
    assert v.str.fullmatch(rf"\d{{{width}}}").fillna(False).all(), "Invalid geographic identifier"
    return v
def unique(d,key):
    d=d.drop_duplicates()
    if d[key].duplicated().any(): raise ValueError(f"Conflicting duplicates for {key}")
    return d
def read_svi(key,year):
    cols=["FIPS","STATE","COUNTY","RPL_THEMES",*["EP_"+v for v in SVI],*["MP_"+v for v in SVI]]
    d=pd.read_csv(resolve(key),usecols=cols,dtype={"FIPS":"string"})
    d=d.rename(columns={"FIPS":"community_id","STATE":"state","COUNTY":"county","RPL_THEMES":"svi_national_rank",
        **{"EP_"+k:v for k,v in SVI.items()},**{"MP_"+k:v+"_moe" for k,v in SVI.items()}})
    d["community_id"]=fips(d.community_id,5)
    for col in SVI.values():
        d[col]=numeric(d[col],0,100)
        d[col+"_moe"]=numeric(d[col+"_moe"],0)
    d["svi_national_rank"]=numeric(d.svi_national_rank,0,1)
    d["svi_year"]=year
    return unique(d,"community_id")
def read_places():
    use=["CountyFIPS","StateDesc","CountyName","TotalPopulation"]
    for k in DISEASES:
        use += [f"{k}_{v}" for v in ["CrudePrev","Crude95CI","AdjPrev","Adj95CI"]]
    d=pd.read_csv(resolve("places"),usecols=use,dtype={"CountyFIPS":"string"})
    d=d.rename(columns={"CountyFIPS":"community_id","StateDesc":"places_state","CountyName":"places_county","TotalPopulation":"places_total_population",
      **{f"{k}_{v}":f"{name}_{suffix}" for k,name in DISEASES.items() for v,suffix in [("CrudePrev","crude_pct"),("Crude95CI","crude_95ci"),("AdjPrev","age_adjusted_pct"),("Adj95CI","age_adjusted_95ci")]}})
    d["community_id"]=fips(d.community_id,5)
    d["places_total_population"]=numeric(d.places_total_population)
    for name in DISEASES.values():
        for suffix in ["crude_pct","age_adjusted_pct"]: d[f"{name}_{suffix}"]=numeric(d[f"{name}_{suffix}"],0,100)
    d["places_release_year"]=2023
    d["places_measure_year"]=2021
    return unique(d,"community_id")
def read_ahrq():
    # Confirm the chosen columns exist in the uploaded official codebook.
    cb=pd.read_excel(resolve("codebook"),sheet_name="County")
    selected=cb[cb["Variable Name"].isin(AHRQ)].copy()
    assert set(selected["Variable Name"])==set(AHRQ)
    selected["Output column"]=selected["Variable Name"].map(AHRQ)
    selected[["Output column","Variable Name","Variable Label","Data Source"]].to_csv(CLEAN/"ahrq_variable_mapping.csv",index=False)
    d=pd.read_excel(resolve("ahrq"),sheet_name="Data",usecols=["COUNTYFIPS","STATE","COUNTY",*AHRQ],dtype={"COUNTYFIPS":"string"})
    d=d.rename(columns={"COUNTYFIPS":"community_id","STATE":"ahrq_state","COUNTY":"ahrq_county",**AHRQ})
    d["community_id"]=fips(d.community_id,5)
    d["rucc_2013"]=numeric(d.rucc_2013,1,9).where(lambda x:x.mod(1).eq(0))
    for c in AHRQ.values():
        if c!="rucc_2013": d[c]=numeric(d[c],0,100 if c.endswith("_pct") else None)
    d["ahrq_file_year"]=2020
    return unique(d,"community_id")
def read_usda():
    print("Reading large USDA workbook. Please wait...",flush=True)
    book=load_workbook(resolve("usda"),read_only=True,data_only=True)
    sheet=book["Food Access Research Atlas"]
    rows=sheet.iter_rows(max_col=10,values_only=True)
    header=list(next(rows))
    keys=["CensusTract","State","Pop2010","Urban","LILATracts_1And10"]
    indices=[header.index(k) for k in keys]
    records=[]
    for row in rows:
        records.append([row[i] for i in indices])
    book.close()
    d=pd.DataFrame(records,columns=["tract","state","pop2010","urban","lila"])
    d=d[d.tract.notna()].copy()
    d["tract"]=fips(d.tract,11)
    d=unique(d,"tract")
    d["community_id"]=d.tract.str[:5]
    d["pop2010"]=numeric(d.pop2010)
    assert d.pop2010.notna().all() and d.urban.isin([0,1]).all() and d.lila.isin([0,1]).all()
    d["lila_pop"]=d.pop2010*d.lila
    d["rural_tract_pop"]=d.pop2010*(1-d.urban)
    d["rural_lila_pop"]=d.lila_pop*(1-d.urban)
    g=d.groupby("community_id",as_index=False).agg(usda_tract_count=("tract","size"),
        usda_population_2010=("pop2010","sum"),population_in_lila_tracts=("lila_pop","sum"),
        rural_tract_population_2010=("rural_tract_pop","sum"),rural_population_in_lila_tracts=("rural_lila_pop","sum"))
    g["population_in_lila_tracts_pct"]=(100*g.population_in_lila_tracts/g.usda_population_2010.where(g.usda_population_2010>0)).round(4)
    g["rural_tract_population_pct"]=(100*g.rural_tract_population_2010/g.usda_population_2010.where(g.usda_population_2010>0)).round(4)
    g["rural_population_in_lila_tracts_pct"]=(100*g.rural_population_in_lila_tracts/g.rural_tract_population_2010.where(g.rural_tract_population_2010>0)).round(4)
    g["usda_atlas_release_year"]=2019
    return unique(g,"community_id")
def main():
    CLEAN.mkdir(exist_ok=True)
    for name,loader in [("svi_2020",lambda:read_svi("svi2020",2020)),("svi_2022",lambda:read_svi("svi2022",2022)),("places",read_places),("ahrq",read_ahrq),("usda",read_usda)]:
        frame=loader()
        frame.sort_values("community_id").to_csv(CLEAN/(name+".csv"),index=False)
        print(f"{name}: {len(frame)} unique geographic records",flush=True)
    manifest=[]
    for key in FILES:
        p=resolve(key)
        with p.open("rb") as f: checksum=hashlib.file_digest(f,"sha256").hexdigest()
        manifest.append({"source":key,"filename":p.name,"bytes":p.stat().st_size,"sha256":checksum})
    pd.DataFrame(manifest).to_csv(BASE/"source_manifest.csv",index=False)
if __name__=="__main__":main()
