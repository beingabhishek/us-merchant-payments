# US Merchant Payments — Project Continuity
Checkpoint: 2027-01-01 | Phase 1, Step 1.4 user-confirmed complete; Step 1.5 is next

## Resume instructions for a new chat
Act as a senior US merchant acquiring banker, Databricks/PySpark developer and ETL architect. Continue this learning simulation (not an official Barclays design). Do not restart completed phases. Read this checkpoint and any attached Phase 0 documents or actual repository code. Ask for missing implementation details only when necessary. Explain business logic and provide exact file paths, runnable code, notebook cells, parameters, expected results, test cases and a completion checklist. Proceed one step at a time. Do not use Medallion architecture. Prefer reusable Python modules, metadata-driven notebooks and domain-oriented Delta tables. Treat proposed code as untested until user confirms execution. At the end of each step update this checkpoint.

## Scope and architecture
Simulate US merchant acquiring: merchant onboarding, payment request, authorization attempts, capture, clearing, network settlement, merchant fees, refunds, reversals, disputes/chargebacks, merchant funding, ACH and balanced GL accounting. AWS/S3, Databricks, Unity Catalog, Delta Lake, PySpark + Spark SQL, Faker, Git, batch/CDC/streaming. Managed UC volumes initially; external S3 optional. No real PAN, CVV, bank account numbers or personal data. UTC timestamps, America/New_York business dates, USD base currency, DECIMAL(18,2) money and DECIMAL(18,8) FX. Stable source-scoped keys; explicit FK validation (UC keys informational). Preserve authorization attempts and lifecycle events. One capture per request baseline; at most one settlement allocation per clearing record. Partial payout allocations and retry/return policy need refinement. No default table partitioning.

## Phase 0 documents (drafted, not formally approved)
- Barclays_US_Merchant_Payments_Project_Blueprint.docx
- Phase_0_Business_Requirements_Document_v0.1.docx
- Phase_0_Deliverable_2_Source_to_Target_Mapping_v0.1.docx
- Barclays_US_Merchant_Payments_Deliverable_3_ERD_v0.1.docx
- Barclays_US_Merchant_Payments_Deliverable_4.docx (data dictionary and DDL)
- Barclays_US_Merchant_Payments_Deliverable_5_v1.1.docx (source interfaces and notebook parameters; supersedes earlier D5)
Use these as design baseline; attach them to a new chat for exact contracts. Reconcile implementation drift before generating data.

## Phase 1 status
| Step | Scope | Status |
|---|---|---|
| 1.1 | Repository and Git | User confirmed complete |
| 1.2 | UC schemas and volumes | User confirmed complete |
| 1.3 | Metadata and runtime parameters | User confirmed complete |
| 1.4 | Common utilities, audit, logging, exceptions | User confirmed complete on 2027-01-01 |
| 1.5 | Faker merchant and reference generation | Next |
| 1.6 | Payment lifecycle generation | Pending |
| 1.7 | CSV/JSON/Parquet/fixed-width publication | Pending |
| 1.8 | Control manifests | Pending |
| 1.9 | Inject data-quality defects | Pending |
| 1.10 | End-to-end source validation | Pending |

## Repository and infrastructure
Repository `us-merchant-payments`, branches main, develop, feature/phase-1-setup. Actual Git URL/commit not known. Paths: notebooks/{setup,generation,ingestion,transformation,reconciliation,development}; config/{environments,sources,generation}; src/merchant_payments/{common,generators,ingestion,quality,audit}; sql/{ddl,transformations,reconciliation}; resources/jobs; tests/{unit,integration}; docs/phase_0; databricks.yml; pyproject.toml; requirements.txt (Faker, pytest; Spark runtime provided); .gitignore (exclude secrets and generated data).
Environment JSON: dev→dev, test→test, prod→main (adjust to authorized catalog). Six schemas reference, payments, settlement, banking, finance, control. Four managed volumes under control: source_landing, source_rejected, source_archive, checkpoints. Notebook notebooks/setup/00_setup_environment: ENV, DRY_RUN=true, CREATE_CATALOG, CONFIG_ROOT; loads JSON, validates identifiers, CREATE IF NOT EXISTS, SHOW SCHEMAS/VOLUMES, creates directories. User edited indentation in directory loop and removed display(schema_df); no semantic change intended. Metadata now drives directory list.

## Domain model (27 baseline tables)
- reference: merchant, merchant_master (SCD2), terminal, fee_pricing_rule, fx_rate
- payments: payment_request, payment_authorisation, card_transaction, payment_clearing, payment_refund, payment_reversal, payment_chargeback, dispute_event, merchant_fee
- settlement: settlement_batch, payment_settlement
- banking: merchant_account, merchant_payout, payout_line
- finance: accounting_journal, accounting_entry, gl_account
- control: reconciliation_run, reconciliation_break, source_file_registry, processing_run_audit, run_input
Additional proposed tables: reference.customer_kyc, payments.fraud_risk_event, banking.ach_confirmation, control.processing_watermark. GL master generation also required. DDL and mappings must be reconciled with D4.

## Parameters and metadata (Step 1.3)
RuntimeParameters frozen dataclass: env, dataset, run_date (ISO YYYY-MM-DD), run_mode (FULL/INCREMENTAL/REPLAY), run_id (unique attempt UUID if blank), dry_run, file_id (mandatory only for REPLAY). Proposed future CONFIG_VERSION, PROFILE, SEED, RECORD_COUNT. Derive CATALOG, SCHEMA, TABLE, FILE_TYPE, SOURCE_PATH, WRITE_STRATEGY from metadata, not independent widgets. FULL means selected snapshot/batch scope, not destructive overwrite. Replay uses file registry and must not advance watermark.
config/environments/{dev,test,prod}.json: environment, catalog, schemas map, volumes map (landing/reject/archive/checkpoint), timezone UTC, business_timezone America/New_York, base_currency USD.
config/sources/source_registry.json: config_version, datasets map with source_system, config_file, enabled, dependencies. Currently only merchant_master → payment_request → payment_authorisation registered; expand to all 25 and enforce dependencies.
Dataset JSON shape: dataset, config_version, description, source {system,directory,file_format,file_pattern,delivery_type,read_options}, target {schema_key,table,format,write_strategy}, keys {primary_keys,business_keys}, incremental {enabled,watermark_column,lookback_minutes}, schema [{name,type,nullable}], quality {mandatory_columns,allowed_values,duplicate_strategy,reject_threshold_pct}.
Existing Step 1.3 sample contracts (NOT final D5): merchant_master CSV, MERCHANT_MASTER_*.csv, SCD_TYPE_2, source_system_code/source_merchant_id/merchant_name/mcc_code/merchant_status/country_code/updated_at; payment_request JSON, GATEWAY_PAYMENT_*.json, INSERT_ONLY_MERGE, source_system_code/source_request_id/source_merchant_id/transaction_amount/currency_code/transaction_channel/card_token/event_timestamp; payment_authorisation Parquet, AUTH_TRANSACTION_*.parquet, INSERT_ONLY_MERGE, source_system_code/source_authorisation_id/source_request_id/attempt_number/authorised_amount/authorisation_status/response_code/event_timestamp. These differ from D5 fields below. Do not silently generate against the wrong schema.
Common module APIs:
- config_loader.py: ConfigLoader(config_root); validate_identifier(value), read_json(path) static methods; load_environment(env), load_registry(), load_dataset(dataset) cached; get_enabled_datasets(). User edited whitespace only. Cached dictionaries treated read-only.
- parameters.py: RuntimeParameters(...).validate() returns self.
- path_utils.py: resolve_paths(environment_config,dataset_config,run_date) returns catalog, source_root, source_path, manifest_path, archive_path, reject_path, checkpoint_path, target_schema, target_table. User edited call indentation only.
- schema_builder.py: resolve_data_type(type), build_schema(schema_config) → StructType; supports string/integer/long/double/boolean/date/timestamp/decimal(p,s); duplicate column check. User edited whitespace only.
- notebooks/development/01_test_configuration: imports via PROJECT_ROOT/src (Path.cwd().parents[1] assumption; override absolute path if needed), dynamic dataset dropdown, validates params, loads ENV_CONFIG/DATASET_CONFIG/PATHS, derives SOURCE_SCHEMA, dry-run preview or Spark read. User confirmed completion.
Current path convention: /Volumes/{catalog}/control/source_landing/{source.directory}/incoming/business_date={run_date}; manifest under control/business_date=...; archive/reject separate volumes; checkpoint stable per dataset (no date). D5 originally dataset-specific directories and sibling archive/rejected/control; reconcile explicitly, favor dataset-specific names to avoid mixing gateway/capture files. Existing directories not deleted.

## Step 1.4 utility APIs and validation status (user-confirmed complete)
- common/logger.py: get_logger(name='merchant_payments',run_id='NA',dataset='NA',env='NA',level='INFO') returns LoggerAdapter with UTC logs and context. Avoid sensitive values and raw exception traces.
- common/exception_handler.py: MerchantPaymentsError MP000; ConfigurationError MP001; ParameterValidationError MP002; SourceFileError MP003; SchemaValidationError MP004; DataQualityError MP005; TargetWriteError MP006; ReconciliationError MP007; AuditError MP008; ManifestValidationError MP009; fallback MP999.
- common/sql_executor.py: SQLExecutor(spark,logger,dry_run=False).execute(statement,operation='SQL',args=None) for DDL/DML, .query(statement,args=None) for lazy SELECT. No collect on large business data. Parameter markers for values, validated identifiers.
- ingestion/file_reader.py: FileReader(spark,logger).read(dataset_config,source_path); csv/json explicit schema, parquet embedded schema compared by name/type, text raw. validate_schema(df,dataset_config). Lazy read errors can occur at actions. Fixed width parser pending.
- ingestion/file_writer.py: FileWriter(logger,dry_run=False).write(df,target_path,file_format,mode='errorifexists',options=None,single_file=False). Spark part files only; write staging not final delivery; publishing/naming pending. Avoid coalesce(1) at scale.
- audit/audit_manager.py: AuditManager(spark,audit_table,logger,dry_run=False).start_run(params,pipeline_name), complete_run(run_id,source_count=None,accepted_count=None,rejected_count=None,inserted_count=None,updated_count=None), fail_run(run_id,error_code,error_message). Delta processing_run_audit columns: run_id,environment,dataset,pipeline_name,run_date,run_mode,start_timestamp,end_timestamp,duration_seconds,source_count,accepted_count,rejected_count,inserted_count,updated_count,status,error_code,error_message,created_at,updated_at. RUNNING→SUCCESS/FAILED. Unique attempt IDs required; current SQL does not enforce uniqueness. DDL sql/ddl/processing_run_audit.sql uses IDENTIFIER(:audit_table). Compare D4 before migration.
- quality/validation.py: DataQualityValidator(logger).validate(df,dataset_config) → valid_df,rejected_df with reject_reasons array; mandatory null/blank and allowed values only. validate_threshold(source_count,rejected_count,threshold_pct) raises DataQualityError if exceeded. Duplicate/FK/amount checks pending. Validate count bounds; persist rejects before threshold failure in production.
- audit/watermark_manager.py: WatermarkManager(spark,table_name,logger,dry_run=False).get_watermark(dataset,env), get_start_timestamp(dataset,env,lookback_minutes=60), update_watermark(dataset,env,watermark_column,watermark_value,run_id). Monotonic MERGE. DDL sql/ddl/processing_watermark.sql: dataset,environment,watermark_column,watermark_value,last_success_run_id,updated_at. Serialize per dataset/env; update only after durable writes/validation, never replay. D5 48-hour overlap differs from current 60-minute example; align. File registry authoritative for late files.
- ingestion/manifest_validator.py: ManifestValidator.calculate_checksum(file_path) SHA256 chunked 1MB; validate(manifest_path,source_file_path,actual_record_count) checks required subset, READY, filename, count, algorithm, hash. Full D5 metadata and financial totals pending.
- notebooks/development/02_test_utilities: validation notebook supplied and user confirmed Step 1.4 complete on 2027-01-01. Test scope: logging, exceptions, SQL dry run, invalid format, mandatory-column validation, allowed values, rejection threshold, audit success/failure/dry run, empty and monotonic watermark, manifest checksum/count mismatch, and file-writer dry run (15 test cases). Merchant test fixture: four rows, two valid and two rejected; rejection rate 50%, above the 2% threshold. User did not provide a cell-by-cell execution report, test output, runtime version, or commit SHA; do not invent these. Treat Step 1.4 as user-confirmed complete, while retaining runtime compatibility, concurrency and production-hardening gaps below. Actual target business-data writing and final file publication remain out of scope.

## D5 source interface baseline (25 datasets, 18 systems)
Format/mode and source columns (verify exact types and nullability in D5):
| System / dataset | Format / mode | Source fields |
|---|---|---|
| 01 merchant_master | CSV snapshot | merchant_id, merchant_business_id, legal_name, mcc, country_code, status, effective_at |
| 02 payment_request | JSON append | request_id, merchant_id, terminal_id, idempotency_key, card_token, network, requested_amount, currency_code, requested_at |
| 02 capture | JSON append | transaction_id, request_id, auth_id, account_id, captured_amount, currency_code, status, captured_at |
| 03 payment_authorisation | Parquet append | auth_id, request_id, attempt_no, status, response_code, approved_amount, currency_code, authorised_at |
| 04 visa / 05 mastercard (two datasets) | fixed width sequence | network_reference, transaction_id, record_type, amount, currency_code, business_date |
| 06 payment_clearing | Parquet append | clearing_id, transaction_id, network_reference, record_type, amount, currency_code, business_date, status |
| 07 settlement_batch | CSV versioned | batch_id, network, business_date, currency_code, control_total, status |
| 07 payment_settlement | CSV append | settlement_line_id, batch_id, clearing_id, gross_amount, network_deduction, net_amount, currency_code, fx_rate_id |
| 08 payment_refund | JSON versioned | refund_id, transaction_id, amount, currency_code, status, event_at |
| 09 payment_reversal | JSON versioned | reversal_id, auth_id, transaction_id, amount, currency_code, status, event_at |
| 10 payment_chargeback | CSV versioned | dispute_id, transaction_id, amount, currency_code, reason_code, status, opened_at |
| 10 dispute_event | JSON append | dispute_event_id, dispute_id, stage, event_at, deadline |
| 11 fee_pricing_rule | CSV snapshot | fee_rule_id, merchant_id, currency_code, rate, fixed_fee, valid_from, valid_to, priority |
| 11 merchant_fee | CSV append | fee_id, transaction_id, fee_rule_id, fee_type, amount, currency_code, assessed_at |
| 12 fx_rate | CSV append | fx_rate_id, base_currency, quote_currency, rate, rate_type, effective_at, provider |
| 13 customer_kyc | JSON CDC | customer_id, customer_token, kyc_status, country_code, effective_at |
| 14 fraud_risk | JSON append | risk_event_id, request_id, risk_score, decision, rule_code, event_at |
| 15 terminal_master | CSV snapshot | terminal_id, merchant_id, channel, status |
| 16 merchant_account | CSV CDC | account_id, merchant_id, account_token, currency_code, status, valid_from, valid_to |
| 16 merchant_payout | CSV append | payout_id, account_id, amount, currency_code, value_date, rail, external_reference |
| 16 payout_line | CSV append | payout_line_id, payout_id, settlement_line_id, gross_amount, fee_amount, adjustment_amount, net_amount |
| 17 ach | fixed width sequence | trace_id, payout_id, amount, currency_code, status, value_date |
| 18 accounting_journal | CSV append | journal_id, accounting_date, currency_code, status |
| 18 accounting_entry | CSV append | entry_id, journal_id, gl_account_id, debit_amount, credit_amount, transaction_id, payout_id |
Versioned and CDC records add event_version (BIGINT starting 1), change_at; CDC adds op I/U/D. Capture maps to card_transaction, visa/mastercard to clearing evidence, terminal_master to terminal, fraud_risk to fraud_risk_event, ach to ach_confirmation. Merchant master maps to merchant and merchant_master. Others mostly same name. Check D4/D5.

## Delivery and financial rules
Immutable filename SOURCE_DATASET_YYYYMMDD_HHMMSS_NNNN.ext; unique sequence per dataset/date; publish manifest last per physical file. CSV UTF8 RFC4180 header, empty null; NDJSON one object per line with decimal strings; Parquet explicit schema; fixed width ASCII LF. Visa/Mastercard field widths 16,16,12,13,3,8; ACH 16,16,13,3,12,8; both 68 bytes excluding LF. Amount sign + 12 minor-unit digits; date YYYYMMDD. Manifest <filename>.manifest.json: source_system,dataset,file_name,business_date,delivery_timestamp,sequence_number,schema_version,delivery_type,record_count,amount_totals (by field/currency),checksum_algorithm SHA-256,checksum,status READY. Same file identity/hash no-op, different hash conflict. Quarantine file-level schema/count/checksum/total failures; row rejects retain lineage. Pending FK up to 48h then break; late backfill. Audit file registry/run_input/run audit. Watermark after durable writes, 48h overlap baseline.
Example $100 Visa capture, settlement gross 100, network deduction 0, net 100, merchant fee 3, payout 97. GL debit receivable 100, credit payable 97 and fee revenue 3; collection debit cash 100 credit receivable 100; payout debit payable 97 credit cash 97. Balanced per currency. Illustrative pricing, not actual bank rates.

## Step 1.4 completion record
- Completion date: 2027-01-01. User explicitly confirmed Step 1.4 completed.
- Validation notebook: notebooks/development/02_test_utilities.
- Validation coverage supplied: 15 cases across common utilities, data quality, audit, watermark, manifest and writer dry-run behavior.
- Test execution evidence: detailed output and individual pass/fail results were not supplied in the conversation. The project status is based on the user confirmation, not independently observed Databricks execution.
- Git commit SHA: not supplied.
- Known implementation caveats remain: IDENTIFIER/parameter-marker runtime compatibility, concurrency/uniqueness, replay, abandoned runs, and production recovery.

## Simulation profiles and next step
Development 100 merchants, 1,000 customers, 200 terminals, 10,000 requests; test 1,000/10,000/2,000/100,000; full 10,000/100,000/20,000/1,000,000; smoke 100 requests. Seed 42, locale en_US, USD. Network Visa 60%, Mastercard 40%; channels POS 55%, ECOMMERCE 35%, MOTO 10%. Synthetic assumptions: decline 4%, duplicates .5%, late 2%, missing mandatory .2%, invalid merchant .1%, refund 5%, chargeback 1%, settlement mismatch .3%, payout failure .5%, corrupt files .1%. Generate clean baseline first, inject defects separately with truth ledger. Declines/refunds are normal business outcomes, not necessarily defects.
Next Step 1.5: proceed to reference-data generation; do not repeat Step 1.4. First reconcile Step 1.3 schemas/paths with D5, extend the registry for merchant_master, terminal_master, customer_kyc, merchant_account, fee_pricing_rule, fx_rate and GL account seed. Build reusable Faker generators and notebooks/generation/01_generate_reference with ENV, DATASET, PROFILE, SEED, RUN_DATE, RECORD_COUNT override, DRY_RUN, RUN_ID. Use deterministic stable IDs and seeded RNG, valid parent-child relationships, synthetic tokens, Decimal amounts and effective dates. Keep cross-dataset dependencies consistent across runs; generate merchant parents before terminals/accounts/pricing. Validate counts, uniqueness, FK, allowed values and effective dates. Use staging output until Step 1.7 publication; do not pretend manifests or target tables are already implemented. No real bank data. Provide incremental code and tests before advancing to 1.6.

## Known gaps / handoff warnings
No direct access to actual Git repo or Databricks execution logs. User confirmed 1.1–1.3, not 1.4. This checkpoint is a summary, not a source-code backup. Actual files in Git take precedence over snippets. D5 source names differ from Step 1.3 samples; resolve before generation. Current config only covers three datasets. Audit schema migration, uniqueness/concurrency, abandoned runs, file registry, replay, SCD2, target merges, rejects, fixed-width parsing, full manifest checks, transactional recovery and full metadata validation remain pending. Avoid raw exception messages leaking source values. Do not claim production readiness. Keep this file updated with date, last tested step, commit SHA, decisions, errors, next step and changed APIs.
