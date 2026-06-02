import logging

import pandas as pd

logger = logging.getLogger(__name__)


def identify_and_remove_duplicated_data(df, subset=None):
    """
    Identifies and removes duplicated rows from the DataFrame.

    Parameters:
    - df: the input DataFrame
    - subset: list of column names to consider for duplicate detection
              (default: all columns)

    Returns:
    - A new DataFrame with duplicates removed
    """
    duplicate_count = df.duplicated(subset=subset).sum()

    if duplicate_count > 0:
        logger.info("-" * 50)
        logger.info("Found %d duplicate rows", duplicate_count)
        logger.info("Shape before: %s", df.shape)

        df_cleaned = df.drop_duplicates(subset=subset, keep='first')
        logger.info("Shape after: %s", df_cleaned.shape)
        logger.info("-" * 50)
        return df_cleaned
    else:
        logger.info("No duplicate rows found")
        return df.copy()


def validate_and_cast_types(df):
    """
    Validate and cast column types for vehicle sales data.

    Casts sale_price and service_cost to numeric, sale_date and service_date
    to datetime, and year to integer. Invalid values are coerced to NaN.

    Parameters:
    - df: the input DataFrame

    Returns:
    - A new DataFrame with corrected column types
    """
    df = df.copy()

    if df.empty:
        logger.debug("Empty DataFrame passed to validate_and_cast_types")
        return df

    numeric_columns = {"sale_price": "float64", "service_cost": "float64"}
    for col, dtype in numeric_columns.items():
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            logger.debug("Cast '%s' to numeric (%s)", col, dtype)

    datetime_columns = ["sale_date", "service_date"]
    for col in datetime_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
            logger.debug("Cast '%s' to datetime", col)

    if "year" in df.columns:
        df["year"] = pd.to_numeric(df["year"], errors='coerce')
        df["year"] = df["year"].astype("Int64")
        logger.debug("Cast 'year' to integer (Int64)")

    return df


def standardize_strings(df):
    """
    Standardize string columns by stripping whitespace and applying title case.

    Processes buyer_name, model, and make columns if they exist in the
    DataFrame.

    Parameters:
    - df: the input DataFrame

    Returns:
    - A new DataFrame with standardized string columns
    """
    df = df.copy()

    if df.empty:
        logger.debug("Empty DataFrame passed to standardize_strings")
        return df

    string_columns = ["buyer_name", "model", "make"]
    for col in string_columns:
        if col in df.columns:
            df[col] = df[col].str.strip().str.title()
            logger.debug("Standardized column '%s' to title case", col)

    return df


def add_derived_columns(df):
    """
    Add derived analytical columns to the DataFrame.

    Adds days_since_sale, total_service_cost_per_vehicle, and
    service_frequency columns based on existing data.

    Parameters:
    - df: the input DataFrame

    Returns:
    - A new DataFrame with additional derived columns
    """
    df = df.copy()

    if df.empty:
        logger.debug("Empty DataFrame passed to add_derived_columns")
        return df

    if "sale_date" in df.columns:
        sale_dates = pd.to_datetime(df["sale_date"], errors='coerce')
        df["days_since_sale"] = (pd.Timestamp.now() - sale_dates).dt.days
        logger.debug("Added 'days_since_sale' column")
    else:
        logger.debug("Column 'sale_date' not found; skipping days_since_sale")

    if "vin" in df.columns and "service_cost" in df.columns:
        cost_per_vehicle = df.groupby("vin")["service_cost"].transform("sum")
        df["total_service_cost_per_vehicle"] = cost_per_vehicle
        logger.debug("Added 'total_service_cost_per_vehicle' column")
    else:
        logger.debug(
            "Columns 'vin' and/or 'service_cost' not found; "
            "skipping total_service_cost_per_vehicle"
        )

    if "vin" in df.columns and "service_date" in df.columns:
        df["service_frequency"] = df.groupby("vin")["service_date"].transform(
            lambda x: x.notna().sum()
        )
        logger.debug("Added 'service_frequency' column")
    else:
        logger.debug(
            "Columns 'vin' and/or 'service_date' not found; "
            "skipping service_frequency"
        )

    return df
