import pandas as pd


def transform(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Cast columns according to mapping and normalize categorical values.

    Normalizations applied:
    - Numeric/date casts as before.
    - String columns: trim surrounding whitespace (but preserve NaN).
    - For columns with `validations` -> `allowed_values`, map values
      case-insensitively (and trimming) to the canonical allowed value
      from the config. This reduces rejections caused by casing/extra
      spaces in the input CSV.
    """
    # 1) basic casts
    for col, dtype in config.get("columns", {}).items():
        if col not in df.columns:
            # missing column in input, skip
            continue

        if dtype == "int":
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
        elif dtype == "float":
            df[col] = pd.to_numeric(df[col], errors="coerce")
        elif dtype == "string":
            # Preserve NA values; strip whitespace for non-null entries
            df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())
        elif dtype == "date":
            # parse to Timestamp, then convert to ISO-formatted string
            # so downstream validation (which expects strings) succeeds.
            df[col] = pd.to_datetime(df[col], errors="coerce")
            # preserve NaT as NaN/NaT, but format valid timestamps to ISO strings
            df[col] = df[col].where(df[col].isna(), df[col].dt.strftime("%Y-%m-%dT%H:%M:%S"))

    # 2) normalize categorical values according to validations.allowed_values
    validations = config.get("validations", {})
    for col, rules in validations.items():
        if col not in df.columns:
            continue

        allowed = rules.get("allowed_values")
        if not allowed:
            continue

        # Build a case-insensitive mapping: normalized_key -> canonical_allowed_value
        mapping = {str(v).strip().lower(): v for v in allowed}

        def _map_val(x):
            if pd.isna(x):
                return x
            key = str(x).strip().lower()
            return mapping.get(key, x)

        df[col] = df[col].apply(_map_val)

    return df

