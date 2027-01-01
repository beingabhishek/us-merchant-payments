# Step 1.5.1 — Source / Target Contract Reconciliation

**Status:** Draft for user review  
**Prepared:** 2027-01-01  
**Base branch:** `main`  
**Base commit:** `2599900eac8f3e67552a570d44bf239d01524b6f`  
**Working branch:** `feature/step-1.5.1-schema-reconciliation`  
**Scope:** Reconciliation only. No generator code, source configuration, DDL, or main-branch changes are included.

## 1. Executive summary

The repository's three Step 1.3 source configurations are not aligned with the D5 v1.1 interface summary recorded in `PROJECT_CONTINUITY.md`. The drift affects field names, key definitions, delivery semantics, watermark settings, and source-to-target mapping.

The original D4 and D5 Word documents are referenced by the continuity file but are **not present at the documented `docs/phase_0/` paths in the current `main` branch**. GitHub code search also returned no D4/D5 contract files. Therefore:

- D5 field lists below are transcribed from the repository continuity checkpoint, not verified against the original D5 v1.1 document.
- Exact D4 target DDL, target column names/types/nullability, constraints, surrogate-key rules, and relationship cardinalities remain unverified.
- No missing D4 rule has been invented. Items requiring the actual D4/D5 documents are explicitly marked **BLOCKED / USER REVIEW**.
- The report proposes a reconciliation direction; it does not authorize changing the source configs or target DDL.

## 2. Repository state and safety

Repository: `beingabhishek/us-merchant-payments`  
Default branch: `main`  
Main HEAD at inspection: `2599900eac8f3e67552a570d44bf239d01524b6f`  
Repository is public; connected GitHub integration has push permission.  
Branches returned by GitHub: `main` only. The `develop` and `feature/phase-1-setup` names in the continuity file are stale/not present at inspection.  
Open/recent PRs returned: none.

A feature branch was created from the confirmed main ref:

`feature/step-1.5.1-schema-reconciliation`

No file was changed on `main`. This report is the only intended addition on the feature branch for this step.

## 3. Evidence reviewed

### 3.1 Repository files

- `PROJECT_CONTINUITY.md`
- `config/sources/source_registry.json`
- `config/sources/merchant_master.json`
- `config/sources/payment_request.json`
- `config/sources/payment_authorisation.json`
- `config/generation/simulation_config.json`
- `config/environments/dev.json`
- `sql/ddl/processing_run_audit.sql`
- `sql/ddl/processing_watermark.sql`

The source JSONs were fetched from `main`; their current blob SHAs were:
- `source_registry.json`: `dc1a01b5c80a646c563c5cd3361f8a0427db83d5`
- `merchant_master.json`: `13ee4bcf1a682db271046245fc0703349bd11562`
- `payment_request.json`: `ceeb1cf143fe55970677c5eb5dedc6a5ef81ddaa`
- `payment_authorisation.json`: `02891a2ae9bbe93d0defbf55fcb8f783c2584eba`

### 3.2 Contract availability

The continuity file names these Phase 0 documents:
- `Barclays_US_Merchant_Payments_Deliverable_4.docx` (data dictionary and DDL)
- `Barclays_US_Merchant_Payments_Deliverable_5_v1.1.docx` (source interfaces and notebook parameters; supersedes earlier D5)
- Source-to-target mapping v0.1 and ERD v0.1.

Fetch attempts at the documented `docs/phase_0/` paths returned 404. These documents are not available in the inspected repository at those paths. The continuity checkpoint itself says the Phase 0 documents are drafts, not formally approved.

## 4. Current implementation versus D5 checkpoint summary

Important: the D5 side below is a checkpoint summary and must be checked against the original D5 v1.1 before approval.

### 4.1 merchant_master

| Concern | Current main config | D5 v1.1 checkpoint summary | Reconciliation proposal |
|---|---|---|---|
| Source system | `MERCHANT_MASTER` | merchant master source (system ID not stated in summary) | Retain source system only after confirming D5 system identifier |
| Format / delivery | CSV / `FULL_SNAPSHOT` | CSV snapshot | Semantics broadly align; confirm snapshot cadence and versioning |
| Source columns | `source_system_code, source_merchant_id, merchant_name, mcc_code, merchant_status, country_code, updated_at` | `merchant_id, merchant_business_id, legal_name, mcc, country_code, status, effective_at` | Replace sample fields with D5 names only after exact contract verification |
| Current business key | `(source_system_code, source_merchant_id)` | Not specified in checkpoint | Candidate natural key: D5 `merchant_id` scoped by source system; confirm |
| Current PK | `merchant_version_id` | Not specified in checkpoint | Preserve a surrogate version key only if D4 defines it; do not generate it as source data by default |
| Target | `reference.merchant_master` | Maps to `merchant` and `merchant_master` per checkpoint | Confirm two-target mapping and SCD2 ownership from D4 |
| Write strategy | `SCD_TYPE_2` | CSV snapshot | Confirm whether every snapshot represents full population or effective-dated change feed |

Proposed semantic mapping (not approved):
- D5 `merchant_id` → source-scoped merchant identifier / target merchant natural identifier.
- D5 `merchant_business_id` → business-facing merchant identifier if D4 has a distinct column; otherwise unresolved.
- D5 `legal_name` → legal merchant name.
- D5 `mcc` → merchant category code.
- D5 `country_code` → country code.
- D5 `status` → merchant status.
- D5 `effective_at` → effective-from timestamp/date according to D4; it must not automatically be renamed to `updated_at`.

### 4.2 payment_request

| Concern | Current main config | D5 v1.1 checkpoint summary | Reconciliation proposal |
|---|---|---|---|
| Source system | `PAYMENT_GATEWAY` | payment request system 02 | Confirm exact D5 source-system code |
| Format / delivery | JSON / `INCREMENTAL` | JSON append | Keep append/event semantics; align delivery type vocabulary |
| Source columns | `source_system_code, source_request_id, source_merchant_id, transaction_amount, currency_code, transaction_channel, card_token, event_timestamp` | `request_id, merchant_id, terminal_id, idempotency_key, card_token, network, requested_amount, currency_code, requested_at` | Add terminal, idempotency and network fields; rename fields per D5 |
| Current business key | `(source_system_code, source_request_id)` | Not specified | Candidate source-scoped `request_id`; idempotency key is a separate business control, not assumed PK |
| Current PK | `payment_request_id` | Not specified | D4 must define target surrogate/natural PK |
| Target | `payments.payment_request` | same-name target | Confirm target columns and FK to merchant / terminal |
| Watermark | `event_timestamp`, 60 minutes | `requested_at`; D5 general overlap 48 hours | Candidate watermark `requested_at`; 48-hour overlap per checkpoint, pending exact D5 confirmation |

Proposed semantic mapping (not approved):
- `request_id` → request source identifier.
- `merchant_id` → merchant natural key reference.
- `terminal_id` → terminal natural key reference; nullable/required status is unknown.
- `idempotency_key` → duplicate-submission control key; uniqueness scope/window requires D5/D4.
- `card_token` → synthetic token only; never PAN/CVV.
- `network` → card network; allowed values must come from D5.
- `requested_amount` → monetary amount, likely `DECIMAL(18,2)` per project-wide convention; exact source type must be confirmed.
- `currency_code` → ISO currency code.
- `requested_at` → event timestamp and likely watermark candidate.

### 4.3 payment_authorisation

| Concern | Current main config | D5 v1.1 checkpoint summary | Reconciliation proposal |
|---|---|---|---|
| Source system | `AUTHORISATION` | system 03 payment_authorisation | Confirm exact D5 source-system code |
| Format / delivery | Parquet / `INCREMENTAL` | Parquet append | Keep append semantics |
| Source columns | `source_system_code, source_authorisation_id, source_request_id, attempt_number, authorised_amount, authorisation_status, response_code, event_timestamp` | `auth_id, request_id, attempt_no, status, response_code, approved_amount, currency_code, authorised_at` | Add currency; rename to D5 fields |
| Current business key | `(source_system_code, source_authorisation_id)` | Not specified | Candidate source-scoped `auth_id`; confirm whether each attempt has unique auth_id |
| Current PK | `authorization_attempt_id` | Not specified | D4 must define target PK and attempt uniqueness |
| Target | `payments.payment_authorisation` | same-name target | Confirm target columns and request FK |
| Watermark | `event_timestamp`, 60 minutes | `authorised_at`; D5 general overlap 48 hours | Candidate watermark `authorised_at`; overlap 48 hours pending verification |

Proposed semantic mapping (not approved):
- `auth_id` → authorization identifier.
- `request_id` → request parent key.
- `attempt_no` → attempt sequence number.
- `status` → authorization status.
- `response_code` → network/processor response code.
- `approved_amount` → approved amount; confirm whether this is zero for declines or nullable.
- `currency_code` → currency.
- `authorised_at` → event timestamp and watermark candidate.

The D5 summary and project narrative indicate authorization attempts are retained as separate lifecycle events. Do not collapse attempts to one row per request. The exact key for an attempt and whether `auth_id` is unique across attempts needs confirmation.

## 5. Reference-data scope and dependency proposal

The continuity checkpoint identifies these Step 1.5 reference datasets:
- `merchant_master`
- `terminal_master`
- `customer_kyc`
- `merchant_account`
- `fee_pricing_rule`
- `fx_rate`
- GL account seed

The current registry contains only `merchant_master`, `payment_request`, and `payment_authorisation`. The current simulation profile includes counts for merchants, customers, terminals and payment requests, but does not define field-level generator contracts for the reference datasets.

Proposed dependency graph based only on the fields listed in the D5 checkpoint summary:

```text
merchant_master
  ├── terminal_master (terminal has merchant_id)
  ├── merchant_account (account has merchant_id)
  └── fee_pricing_rule (rule has merchant_id)

customer_kyc (no parent dependency stated in the summary)
fx_rate (independent reference feed)
GL account seed (independent controlled reference seed)
payment_request (depends on merchant_master and terminal_master)
payment_authorisation (depends on payment_request)
```

Cautions:
- Customer-to-merchant/account relationships are not stated; do not invent them.
- Whether `fee_pricing_rule` is merchant-specific, globally scoped, or supports both requires D4/D5 confirmation. The checkpoint summary lists `merchant_id`.
- `fx_rate` key uniqueness likely involves currency pair, rate type and effective timestamp, but the contract does not specify its PK. Do not implement that key without D4.
- GL account seed is mentioned in the continuity file, but the D5 dataset inventory does not list a GL account source interface. D4 must define its chart-of-accounts fields, account code uniqueness, account classifications and control rules. Treat it as a controlled synthetic seed, not a fabricated D5 feed.
- Merchant/customer/terminal/account counts in simulation profiles are generation targets, not source-contract requirements.

## 6. Cross-dataset keys and FK candidates

| Child dataset | Parent | Candidate relationship from available fields | Status |
|---|---|---|---|
| terminal_master | merchant_master | `terminal_master.merchant_id` → merchant identifier | D5 summary supports field names; nullability/cardinality needs contract |
| merchant_account | merchant_master | `merchant_account.merchant_id` → merchant identifier | D5 summary supports field names; cardinality unknown |
| fee_pricing_rule | merchant_master | `fee_pricing_rule.merchant_id` → merchant identifier | Checkpoint lists merchant_id; global/default rule handling unknown |
| payment_request | merchant_master | `payment_request.merchant_id` → merchant identifier | Strong candidate; exact target FK mapping needs D4 |
| payment_request | terminal_master | `payment_request.terminal_id` → terminal identifier | Strong candidate; optionality unknown |
| payment_authorisation | payment_request | `payment_authorisation.request_id` → request identifier | Strong candidate |
| merchant_payout | merchant_account | `merchant_payout.account_id` → account identifier | Later lifecycle dependency; not part of current reference generation |
| payment_settlement | payment_clearing / settlement_batch | IDs in checkpoint summary | Later phase; not part of Step 1.5.1 implementation |

Stable source-scoped key pattern is already a project-wide design principle. Exact target surrogate key construction, natural key scope, uniqueness and SCD2 versioning are D4 decisions and remain open.

## 7. Generator requirements proposed for Step 1.5.2+

These are requirements to carry forward after contract approval, not implementation in this step:

1. Read generator field contracts from the reconciled dataset metadata; avoid parallel hard-coded schemas.
2. Deterministic generation from explicit `PROFILE`, `SEED`, and stable business identifiers. Re-running a profile with the same seed should reproduce the same reference population.
3. Generate parent datasets before dependent children; preserve stable IDs across profile runs so payment events can refer to the same reference population.
4. Use Faker locale `en_US`, base currency USD, UTC timestamps and America/New_York business-date semantics as stated in project continuity.
5. Use synthetic card/account tokens only. Never generate or persist real PAN, CVV, bank account numbers or real personal data.
6. Use `Decimal`-safe money generation and the project convention `DECIMAL(18,2)`; FX precision follows the project convention `DECIMAL(18,8)`, pending source type confirmation.
7. Generate effective-dated rows with valid intervals; no overlapping active versions for a business key unless D4 explicitly permits them.
8. Validate row counts, nullability, allowed values, uniqueness, FK integrity, effective-date intervals and deterministic repeatability.
9. Keep reference generation separate from defect injection. Declines, refunds and chargebacks are normal lifecycle outcomes; intentional data-quality defects belong in the later defect-injection step.
10. Write to an isolated generation/staging location. Do not introduce final file naming, manifests or publication behavior ahead of Steps 1.7–1.8.
11. Reuse Step 1.3 `ConfigLoader`, `RuntimeParameters`, path utilities and Step 1.4 logging/audit/quality utilities. Do not rewrite completed modules.
12. Preserve the current domain-oriented Unity Catalog schemas (`reference`, `payments`, `settlement`, `banking`, `finance`, `control`). Do not introduce bronze/silver/gold or any Medallion layers.

## 8. Metadata/config changes proposed (not yet applied)

After the missing contracts are reviewed, prepare a separate change set to:

1. Replace the three sample schemas with the verified D5 v1.1 source field names, exact types, nullability and read options.
2. Add any missing source fields, especially `terminal_id`, `idempotency_key`, `network` and authorization `currency_code`, only as verified by D5.
3. Reconcile `merchant_master` SCD2 semantics and the two target mappings (`merchant` and `merchant_master`) against D4.
4. Align registry dataset names, source-system identifiers, config filenames, dependencies and enabled flags to the complete source inventory.
5. Replace current 60-minute lookbacks with the D5 overlap policy only after confirming the exact D5 requirement; the checkpoint says 48 hours.
6. Separate source business keys from target surrogate keys. The current config puts target-looking IDs in `primary_keys` even though those columns are absent from source schemas; clarify metadata semantics.
7. Add schema-contract metadata for event version/change operation where required by versioned/CDC feeds, based on exact D5 delivery modes.
8. Define generator-only metadata/profile counts separately from source-ingestion contracts if a dataset is synthetic-only (notably GL account seed).
9. Update tests to assert source contract schema, key definitions, dependencies, referential integrity and deterministic generation.

No config/DDL changes are included in this report commit.

## 9. Decisions required from user / missing contract inputs

Please provide or confirm the original D4 and D5 v1.1 files, ideally attached to the project or committed under `docs/phase_0/`. In particular, the following cannot be resolved from the continuity summary:

1. D4 target DDL/data dictionary for `merchant`, `merchant_master`, `terminal`, `customer_kyc`, `merchant_account`, `fee_pricing_rule`, `fx_rate`, and `gl_account`.
2. Exact D5 types, nullability, field lengths, formats, source-system codes, file patterns, delivery cadence and event-version rules.
3. Exact PK and business-key rules, including whether IDs are globally unique or source-scoped.
4. Whether `merchant_id` in D5 maps directly to a target natural key, and the role of `merchant_business_id`.
5. Merchant master SCD2 rules: effective dating, end-date/infinity convention, current-row indicator, late corrections, delete/inactivation handling and snapshot interpretation.
6. Whether authorization `auth_id` is unique per attempt or whether `(request_id, attempt_no)` is the true attempt identity.
7. Terminal requirement/optionality on a payment request and terminal-to-merchant cardinality.
8. Whether customer_kyc is a true D5 source feed or an additional synthetic reference dataset; its relationship to payment requests is not in the listed request fields.
9. FX rate natural key, direction (base/quote), rate types, provider constraints and effective-date uniqueness.
10. GL account chart structure, mandatory seed rows and accounting controls; no D5 source interface for GL account is listed.
11. Whether 48-hour overlap applies to all incremental feeds or only selected datasets. The current sample config uses 60 minutes.

Until these are resolved, field types/nullability and target DDL must remain pending rather than guessed.

## 10. Step 1.5.1 exit criteria

- [x] Current main HEAD, branch list and PR state inspected.
- [x] Existing source registry, three source configs, generation profile, dev environment and control DDL inspected.
- [x] Original D4/D5 file availability checked at documented repository paths.
- [x] Reconciliation report prepared on a feature branch.
- [ ] User supplies/confirms original D4 and D5 v1.1 contracts.
- [ ] User approves key/mapping decisions and any explicit assumptions.
- [ ] Only then proceed to the config/schema change set (next step), keeping generator implementation out of Step 1.5.1.

**No Databricks execution was performed. No source configs or DDL were modified.**
