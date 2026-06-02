import logging
import os
from datetime import datetime
from dotenv import load_dotenv

from src.extract import extract_vehicle_sales_data
from src.transform import (
    add_derived_columns,
    identify_and_remove_duplicated_data,
    standardize_strings,
    validate_and_cast_types,
)
from src.load_data_to_s3 import df_to_s3

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

# Load environment variables (only needed for local/dev testing)
load_dotenv()

# Read database and AWS credentials from .env
dbname = os.getenv("DB_NAME")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
aws_access_key_id = os.getenv("aws_access_key_id")
aws_secret_access_key = os.getenv("aws_secret_access_key_id")

# Track start time
start_time = datetime.now()

# Step 1: Extract data
print("\n🚗 Extracting and transforming vehicle sales + service data...")
vehicle_sales_df = extract_vehicle_sales_data(dbname, host, port, user, password)
print("✅ Extraction complete")

# Step 2: Validate and cast column types
print("\n🔢 Validating and casting column types...")
vehicle_sales_df = validate_and_cast_types(vehicle_sales_df)
print("✅ Type validation complete")

# Step 3: Standardize string columns
print("\n🔤 Standardizing string columns...")
vehicle_sales_df = standardize_strings(vehicle_sales_df)
print("✅ String standardization complete")

# Step 4: Remove duplicates
print("\n🧹 Removing duplicated rows...")
vehicle_sales_deduped = identify_and_remove_duplicated_data(vehicle_sales_df)
print("✅ Deduplication complete")

# Step 5: Add derived columns
print("\n➕ Adding derived columns...")
vehicle_sales_deduped = add_derived_columns(vehicle_sales_deduped)
print("✅ Derived columns added")

# Step 6: Upload to S3
print("\n☁️ Uploading cleaned data to S3...")
s3_bucket = 'cognition-devin'
key = 'auto_oem/etl/vehicle_sales_deduped.csv'

df_to_s3(vehicle_sales_deduped, key, s3_bucket, aws_access_key_id, aws_secret_access_key)
print("✅ Data successfully uploaded to S3")

# Step 7: Execution time
execution_time = datetime.now() - start_time
print(f"\n⏱️ Total execution time: {execution_time}")
