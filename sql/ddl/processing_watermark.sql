CREATE TABLE IF NOT EXISTS IDENTIFIER(:watermark_table) (
    dataset STRING NOT NULL,
    environment STRING NOT NULL,
    watermark_column STRING,
    watermark_value TIMESTAMP,
    last_success_run_id STRING,
    updated_at TIMESTAMP
) USING DELTA;