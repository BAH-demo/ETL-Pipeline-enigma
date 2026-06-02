import logging

import boto3
import botocore.exceptions
from botocore.config import Config
from io import StringIO

logger = logging.getLogger(__name__)


def connect_to_s3(aws_access_key_id, aws_secret_access_key, region_name='us-west-2'):
    config = Config(retries={'max_attempts': 3, 'mode': 'standard'})
    return boto3.client(
        "s3",
        region_name=region_name,
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key,
        config=config
    )


def df_to_s3(df, key, s3_bucket, aws_access_key_id, aws_secret_access_key, region_name='us-west-2'):
    csv_buffer = StringIO()
    df.to_csv(csv_buffer, index=False)

    try:
        s3_client = connect_to_s3(aws_access_key_id, aws_secret_access_key, region_name)
        s3_client.put_object(Bucket=s3_bucket, Key=key, Body=csv_buffer.getvalue())
        logger.info(f"Uploaded {len(df)} rows to s3://{s3_bucket}/{key}")
    except botocore.exceptions.ClientError as e:
        logger.error(f"Failed to upload to S3: {e}")
        raise
