CREATE TABLE IF NOT EXISTS INDENTIFER(:audit_table) (
    run_id STRING NOT NULL,
    environment STRING NOT NULL,
    dataset STRING NOT NULL
    pipeline_name STRING NOT NULL,
    run_date STRING NOT NULL,
    run_mode STRING NOT NUll,

    start_timestamp TIMESTAMP,
    end_timestamp TIMESTAMP,
    duration_seconds DOUBE,

    source_count BIGINT,
    accepted_count BIGINT,
    rejected_count BIGINT,
    inserted_count BIGINT,
    updated_counter BIGINT,

    status STRING NOT NULL,
    error_code STRING,
    error_message STRING,


    created_at TIMESTAMP,
    updated_at TIMESTAMP, 

) USING DELTA;