"""Build the reproducible UC09 real-data pipeline from original government files."""
import argparse
import data_cleaning, data_integration,validate_dataset,eda
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--use-extracts",action="store_true",help="Use the tested small pre-extracted source tables without rereading the large raw files.")
    args=parser.parse_args()
    if not args.use_extracts: data_cleaning.main()
    data_integration.main()
    validate_dataset.main()
    eda.main()
