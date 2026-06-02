import logging

import psycopg2
import pandas as pd

logger = logging.getLogger(__name__)


def connect_to_postgres(dbname, host, port, user, password):
    """Connects to a local or remote PostgreSQL database"""
    conn = psycopg2.connect(
        dbname=dbname,
        host=host,
        port=port,
        user=user,
        password=password
    )
    logger.info("Connected to PostgreSQL")
    return conn


def extract_vehicle_sales_data(dbname, host, port, user, password):
    """
    Extract and transform vehicle sales and service data.
    - Extracts sales and service records as separate queries to avoid cartesian products
    - Replaces null service type/cost with defaults
    - Includes vehicle make column
    - Formats dates as datetime
    """
    conn = connect_to_postgres(dbname, host, port, user, password)

    try:
        sales_query = """
        SELECT
            v.vin,
            v.make,
            v.model,
            v.year,
            d.name AS dealership_name,
            d.region,
            s.sale_date,
            s.sale_price,
            s.buyer_name
        FROM vehicles v
        JOIN dealerships d ON v.dealership_id = d.id
        LEFT JOIN sales_transactions s ON v.vin = s.vin
        """

        service_query = """
        SELECT
            v.vin,
            sr.service_date,
            COALESCE(sr.service_type, 'Unknown') AS service_type,
            COALESCE(sr.service_cost, 0) AS service_cost
        FROM vehicles v
        LEFT JOIN service_records sr ON v.vin = sr.vin
        """

        sales_df = pd.read_sql(sales_query, conn)
        service_df = pd.read_sql(service_query, conn)

        df = sales_df.merge(service_df, on="vin", how="outer")

        df['sale_date'] = pd.to_datetime(df['sale_date'], errors='coerce')
        df['service_date'] = pd.to_datetime(df['service_date'], errors='coerce')

        logger.info("Extracted rows: %d", df.shape[0])
        return df
    finally:
        conn.close()
        logger.info("Database connection closed")
