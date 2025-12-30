from pydantic import BaseModel, ValidationError
from typing import Optional
import pandas as pd
from datetime import datetime

class Defect(BaseModel):
    defect_id: int
    product_id: int
    defect_type: str
    defect_location: str
    repair_cost: Optional[float]
    severity: str
    inspection_method: str
    defect_date: Optional[str]

def validate(df: pd.DataFrame, validations: dict):
    valid = []
    rejected = []

    for row in df.to_dict(orient="records"):
        try:
            # If any datetime-like objects (pandas.Timestamp or datetime)
            # are present in the row, convert them to ISO strings because
            # the Defect model expects strings for `defect_date`.
            for k, v in list(row.items()):
                if isinstance(v, (pd.Timestamp, datetime)):
                    row[k] = v.strftime("%Y-%m-%dT%H:%M:%S")

            # 1️⃣ Schema validation
            defect = Defect(**row)

            # 2️⃣ Business rule validation (GENERIC)
            for column, rules in validations.items():
                value = row.get(column)

                # Allowed values check
                if "allowed_values" in rules:
                    # treat NaN / missing as invalid as before, but include reason
                    if pd.isna(value) or value not in rules["allowed_values"]:
                        raise ValueError(
                            f"{column} has invalid value: {value}"
                        )

                # Min value check
                if "min" in rules:
                    if value is not None and value < rules["min"]:
                        raise ValueError(
                            f"{column} is below minimum: {value}"
                        )

                # Max value check
                if "max" in rules:
                    if value is not None and value > rules["max"]:
                        raise ValueError(
                            f"{column} is above maximum: {value}"
                        )

            valid.append(defect.dict())

        except (ValidationError, ValueError) as e:
            # capture rejection reason to help debugging
            rejected.append({"row": row, "reason": str(e)})

    return valid, rejected
