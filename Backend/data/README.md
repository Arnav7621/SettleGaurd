# SettleGuard AI — Data Pipeline

The `data/` module contains the synthetic trade dataset generation pipeline for **SettleGuard AI**.

Its primary purpose is to generate structured mock trade data representing different stages of the securities settlement lifecycle. The generated dataset serves as the initial data foundation for developing and testing SettleGuard AI's settlement risk detection and failure prediction components.

The current implementation generates a dataset of **1,000 synthetic trade records**, covering trade identity, transaction details, client information, delivery and funds positions, timing, market context, and settlement outcomes.

---

## 1. Current Implementation

The initial data generation milestone focuses on translating the defined trade dataset column specification into a working Python pipeline.

### Current capabilities

- Implements all seven logical sections of the trade dataset.
- Generates 1,000 synthetic trade records.
- Uses YAML files for schema definitions and reference data.
- Separates generation logic into individual section generators.
- Supports dependencies between sections, allowing later generators to use previously generated fields.
- Orchestrates the complete generation process through a central pipeline.
- Exports the generated dataset as a CSV file.

### Dataset overview

| Attribute | Value |
|---|---|
| Dataset size | 1,000 records |
| Number of columns | 46 |
| Format | CSV |
| Data type | Synthetic |
| Generation language | Python |
| Configuration format | YAML |

**Note:** The original column-definition document declares 43 columns, but its individual sections contain 46 fields. The implementation currently preserves all 46 specified fields.

---

## 2. Directory Structure

```text
data/
│
├── data.py
│
├── shared/
│   ├── schemas/
│   │   ├── trade_schema.yaml
│   │   ├── generator_columns.yaml
│   │   └── outcome_columns.yaml
│   │
│   └── reference_data/
│       ├── securities.yaml
│       ├── exchanges.yaml
│       ├── clearing_corps.yaml
│       ├── depositories.yaml
│       ├── trade_details.yaml
│       ├── clients.yaml
│       ├── custodians.yaml
│       └── dates.yaml
│
├── utils/
│   ├── __init__.py
│   └── loader.py
│
├── generator/
│   ├── __init__.py
│   ├── schema_loader.py
│   ├── generator.py
│   ├── generator_a.py
│   ├── generator_b.py
│   ├── generator_c.py
│   ├── generator_d.py
│   ├── generator_e.py
│   ├── generator_f.py
│   └── generator_g.py
│
└── store/
    └── trade_dataset.csv
```

### Directory responsibilities

| Directory / File | Responsibility |
|---|---|
| `data.py` | Main entry point for executing the data pipeline |
| `shared/schemas/` | Contains the master dataset schema and column definitions |
| `shared/reference_data/` | Stores static reference data and generation configuration |
| `utils/` | Provides reusable YAML loading utilities |
| `generator/` | Contains the dataset generation logic |
| `store/` | Stores generated dataset files |

---

## 3. Dataset Schema

The dataset is divided into seven logical sections.

| Section | Name | Columns |
|---|---|---:|
| A | Trade Identity | 9 |
| B | Trade Details | 5 |
| C | Client and Custodian | 4 |
| D | Delivery and Funds Position | 5 |
| E | Timing | 5 |
| F | History and Market Context | 10 |
| G | Outcomes | 8 |
| | **Total** | **46** |

### Section A — Trade Identity

Contains the fundamental identification and settlement information associated with each trade.

Includes:
- `trade_id`
- `trade_date`
- `settlement_date`
- `settlement_cycle`
- `exchange`
- `clearing_corp`
- `depository`
- `isin`
- `symbol`

### Section B — Trade Details

Contains the transaction-specific information.

Includes:
- `side`
- `quantity`
- `price`
- `notional_inr`
- `trade_time`

The notional value is derived from the quantity and price.

### Section C — Client and Custodian

Represents the client associated with the trade and whether custodian confirmation is required.

Includes:
- `client_id`
- `client_type`
- `custodian_id`
- `requires_custodian_confirmation`

Client and custodian information is populated using the corresponding YAML reference files.

### Section D — Delivery and Funds Position

Represents the availability of securities and funds required to complete settlement.

Includes:
- `demat_holding_qty`
- `holding_coverage_ratio`
- `shares_pledged_qty`
- `funds_available_inr`
- `funds_coverage_ratio`

The coverage ratios are derived from the corresponding holdings, funds, quantity, and notional values.

### Section E — Timing

Contains trade confirmation and settlement cutoff information.

Includes:
- `confirmation_time`
- `confirmation_lag_min`
- `payin_cutoff_time`
- `minutes_to_cutoff`
- `is_confirmed`

This section models confirmation status and the time remaining before the pay-in cutoff.

### Section F — History and Market Context

Contains historical client, custodian, and security-level information, along with relevant calendar indicators.

Includes:
- `client_fail_rate_30d`
- `custodian_fail_rate_30d`
- `security_delivery_pct`
- `adv_20d`
- `qty_to_adv_ratio`
- `volatility_20d`
- `is_price_band_stock`
- `is_expiry_day`
- `is_month_end`
- `is_market_holiday_adjacent`

### Section G — Outcomes

Contains the generated settlement outcome and associated failure information.

Includes:
- `failed`
- `fail_reason`
- `auction_price_diff_inr`
- `penalty_inr`
- `funding_cost_inr`
- `total_fail_cost_inr`
- `fix_type`
- `fix_time_min`

This section generates the initial synthetic settlement outcome labels and associated cost estimates.

---

## 4. Schema and Reference Data Management

The pipeline separates dataset structure from generation logic.

### Schema definitions

Located in `shared/schemas/`.

| File | Purpose |
|---|---|
| `trade_schema.yaml` | Master schema manifest |
| `generator_columns.yaml` | Column definitions for Sections A–F |
| `outcome_columns.yaml` | Column definitions for Section G |

The schema loader reads these definitions and initializes the DataFrame before generation begins.

### Reference data

Located in `shared/reference_data/`.

| File | Purpose |
|---|---|
| `securities.yaml` | Security identifiers and market attributes |
| `exchanges.yaml` | Exchange reference values |
| `clearing_corps.yaml` | Clearing corporation reference values |
| `depositories.yaml` | Depository reference values |
| `trade_details.yaml` | Trade-side, quantity, price, and trading-session configuration |
| `clients.yaml` | Client records, client types, custodian associations, and historical failure rates |
| `custodians.yaml` | Custodian records and historical failure rates |
| `dates.yaml` | Dataset date range and calendar reference dates |

Static and reference information is loaded through reusable functions in `utils/loader.py`.

This separation allows reference data and configuration values to be modified without unnecessarily changing the generation logic.

---

## 5. Generation Architecture

The pipeline follows a section-based generation approach.

Each section has an independent generator module responsible for populating its corresponding columns.

| Module | Responsibility |
|---|---|
| `generator_a.py` | Trade Identity |
| `generator_b.py` | Trade Details |
| `generator_c.py` | Client and Custodian |
| `generator_d.py` | Delivery and Funds Position |
| `generator_e.py` | Timing |
| `generator_f.py` | History and Market Context |
| `generator_g.py` | Outcomes |

Each generator follows a common function interface:

```python
def generate_section_x(df, n):
    ...
    return df
```

The generator receives the existing DataFrame, populates its respective columns, and returns the updated DataFrame.

### Generation sequence

The sections are generated sequentially in the following order:

```text
Schema Initialization
        |
        v
Section A - Trade Identity
        |
        v
Section B - Trade Details
        |
        v
Section C - Client and Custodian
        |
        v
Section D - Delivery and Funds Position
        |
        v
Section E - Timing
        |
        v
Section F - History and Market Context
        |
        v
Section G - Outcomes
        |
        v
CSV Export
```

This order allows downstream sections to use information generated by earlier sections.

For example:
- Section D uses the trade side, quantity, and notional value.
- Section E uses trade and settlement dates.
- Section F uses client, custodian, and security information.
- Section G uses the previously generated trade, position, and timing information to generate settlement outcomes.

---

## 6. Pipeline Execution

The main entry point for the data pipeline is:

```text
data/data.py
```

The pipeline can be executed from the `Backend` directory.

### Command

```bash
python data/data.py
```

### Execution flow

1. `data.py` configures the Python import path.
2. The main generator is imported from `generator/generator.py`.
3. The schema loader initializes the dataset structure.
4. Sections A–G are generated sequentially.
5. The completed DataFrame is returned.
6. Dataset information and a preview are displayed.
7. The generated dataset is exported to the storage directory.

### Dataset configuration

The current dataset size is configured in `generator/generator.py`:

```python
DATASET_SIZE = 1000
```

The output filename is:

```python
OUTPUT_FILENAME = "trade_dataset.csv"
```

---

## 7. Output

The generated dataset is stored in:

```text
data/store/trade_dataset.csv
```

The output directory is resolved relative to the generator module, so the CSV export location does not depend on the terminal's current working directory.

The dataset is exported using Pandas:

```python
df.to_csv(output_path, index=False)
```

The generated CSV can subsequently be loaded for analysis, validation, feature engineering, and model development.

---

## 8. Dependencies

The current pipeline uses the following Python libraries:

| Library | Usage |
|---|---|
| NumPy | Random data generation and numerical operations |
| Pandas | DataFrame creation, manipulation, and CSV export |
| PyYAML | Loading YAML schemas and reference data |

Additional project dependencies may be used by other backend components.

Install the relevant dependencies using:

```bash
pip install numpy pandas pyyaml
```

---

## 9. Current Limitations and Pending Work

The current implementation represents the initial dataset generation milestone. The generated values are synthetic and use illustrative assumptions rather than calibrated real-world market statistics.

The following areas require further development.

### Data consistency and validation

- Introduce explicit column-level invariants.
- Validate relationships between dependent columns.
- Add cross-column consistency checks.
- Improve handling of nullable fields and conditional values.
- Resolve identified timing and confirmation-state inconsistencies.

### Outcome generation

- Review and refine failure probability assumptions.
- Improve failure reason assignment.
- Refine settlement failure cost calculations.
- Evaluate the relationship between risk indicators and generated outcomes.

### Reference data and market context

- Expand security, client, and custodian reference data.
- Introduce greater variation in trade dates.
- Improve calendar handling for expiry dates, month-end dates, and market holidays.
- Refine market-related parameters.

### Storage and formats

- Introduce Parquet export alongside CSV.
- Evaluate DuckDB integration for querying and inspecting generated datasets.

These are planned improvements and are not part of the currently completed implementation.

---

## 10. Development Principles

The current data pipeline follows these principles:

1. **Modularity:** Each logical dataset section has its own generator.
2. **Separation of concerns:** Schema definitions, reference data, and generation logic are maintained separately.
3. **Reusability:** Common YAML loading functionality is centralized in the utilities module.
4. **Sequential generation:** Sections are generated in a defined order to support dependencies between fields.
5. **Extensibility:** Additional generation logic, validation components, and storage formats can be introduced without restructuring the entire pipeline.

---

## 11. Current Milestone Status

**Milestone: Initial 1,000-row synthetic trade dataset generation**

The initial implementation has successfully translated the defined trade columns into a modular Python generation pipeline.

The pipeline currently:
- Generates all seven logical sections.
- Produces 1,000 synthetic trade records.
- Populates all 46 defined columns.
- Exports the generated dataset to CSV.

The next development phase will focus on data consistency, validation, and improving the realism of generated settlement outcomes.

---

*SettleGuard AI — Data Generation Pipeline*  
*Current implementation: Initial synthetic dataset generation*