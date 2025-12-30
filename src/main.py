import yaml
import argparse
from reader import read_csv
from transformer import transform
from validator import validate
from writer import write_json
from logger import get_logger

logger = get_logger()

def main(input_path):
    logger.info("Starting defect ingestion pipeline")

    with open("config/mapping.yaml") as f:
        config = yaml.safe_load(f)

    df = read_csv(input_path)
    df = transform(df, config)

    valid, rejected = validate(
    df,
    config["validations"])

    write_json(valid, "data/valid_defects.json")
    write_json(rejected, "data/rejected_defects.json")

    logger.info(f"Valid defects: {len(valid)}")
    logger.info(f"Rejected defects: {len(rejected)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    args = parser.parse_args()

    main(args.input)
