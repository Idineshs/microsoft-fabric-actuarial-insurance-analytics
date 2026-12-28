-- Run in Spark SQL once before V2 in a new schema-enabled Lakehouse.
-- Derived from the record written by nb_12. Existing tables are preserved.
CREATE SCHEMA IF NOT EXISTS audit;
CREATE TABLE IF NOT EXISTS audit.api_ingestion_log (
  ingestion_id STRING, source_system STRING, source_entity STRING,
  api_url STRING, ingestion_timestamp TIMESTAMP, http_status INT,
  records_received BIGINT, records_stored BIGINT, file_size_bytes BIGINT,
  file_path STRING, ingestion_status STRING, error_message STRING,
  run_id STRING, retry_count INT, duration_seconds DOUBLE
) USING DELTA;
