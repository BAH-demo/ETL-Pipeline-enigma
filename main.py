import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
from datetime import datetime
from dotenv import load_dotenv

from src.extract import extract_vehicle_sales_data
from src.transform import identify_and_remove_duplicated_data
from src.load_data_to_s3 import df_to_s3

logger = logging.getLogger(__name__)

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

# Step 2: Remove duplicates
print("\n🧹 Removing duplicated rows...")
vehicle_sales_deduped = identify_and_remove_duplicated_data(vehicle_sales_df)
print("✅ Deduplication complete")

# Step 3: Upload to S3
logger.info("Uploading cleaned data to S3...")
s3_bucket = 'cognition-devin'
now = datetime.now()
key = f'auto_oem/etl/year={now.year}/month={now.month:02d}/day={now.day:02d}/vehicle_sales_deduped.csv'

df_to_s3(vehicle_sales_deduped, key, s3_bucket, aws_access_key_id, aws_secret_access_key)
logger.info("Data successfully uploaded to S3")

# Step 4: Execution time
execution_time = datetime.now() - start_time
print(f"\n⏱️ Total execution time: {execution_time}")
