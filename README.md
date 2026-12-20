# Financial Portfolio Mapping & Standardizer

> **Status:** Active (Google Workspace add-on) · **Stack:** Google Apps Script (V8), HTML5, CSS3, Google Sheets API

A Google Sheets sidebar workflow that normalizes heterogeneous credit and tender portfolio exports into a standardized 22-column table, reducing manual tender-prep effort by roughly 3x.

## Case Study (STAR)
- **Situation:** Incoming credit portfolios and tender packages arrived from multiple partners with inconsistent column orders, date formats, region spellings, and debt breakdowns, forcing analysts into repetitive manual alignment and formula rebuilds.
- **Task:** Standardize multi-source portfolio sheets into a single reporting layout in production without maintaining heavy local infrastructure for day-to-day tender evaluations.
- **Action:** Built a Google Workspace sidebar mapper (`Code_main.gs` and `Dialog.html`) with one-click column picking (`Взяти`) or manual index entry, bulk reads/writes (`getValues()` / `setValues()`), regional normalization, DPD calculation (with date and numeric fallback), and derived risk flags (TOT, age brackets, pensioner status, debt/principal ratios, debt without penalties, and legal-action candidates).
- **Result:** Cut manual tender-evaluation prep time by ~3x in day-to-day use while keeping execution within Apps Script runtime limits.

## Key Features
- **Sidebar Column Mapper (`Dialog.html`):** Map active columns directly from the sheet selection or enter column indices manually.
- **Batch Processing (`Code_main.gs`):** Reads and writes arrays in bulk to avoid per-cell API overhead.
- **Domain Normalization & Stratification:** Normalizes regional variants, calculates DPD and borrower age, and buckets debt, principal, ratios, and risk flags.

## Quick Start & Sample Verification
1. Open the [Live Google Sheets Template](https://docs.google.com/spreadsheets/d/11_woKSQdP1FKHSIBtmVdzFQeK-NQjiv_Z6cmn8W7iSM) (contains synthetic sample data) and create a copy.
2. In the top menu, select **Мапінг портфеля → Відкрити панель мапінгу**.
3. Approve the Google authorization prompt on first run if requested.
4. *(Formal check)* Run the mapper against the synthetic sheet data (or compare with the sample fixture in `samples/`) to verify the 22-column output schema.
<img width="1280" height="893" alt="image" src="https://github.com/user-attachments/assets/1f6c7b93-86e6-4a2e-8636-83ada2741088" />
<img width="1280" height="473" alt="image" src="https://github.com/user-attachments/assets/f26228b9-9dbf-4bf8-a1cf-44244c47875d" />


## Repository Structure
Update paths below if your commit tree differs:

```text
.
├── examples/
│   └── Шаблон 2 лоти.xlsx
├── archive/
    └── v1-desktop/
        ├── README.md
        ├── app.py
        ├── Dashboard.pbix
        ├── input example.csv
        ├── output example.parquet
        ├── config/
        └── scripts/
├── Code_main.gs
├── Dialog.html
└── README.md


```

## Earlier Prototype

An earlier desktop build is documented separately as an existence/mechanics note in [archive/v1-desktop/README.md](https://github.com/Andrew-ilunarity/Financial-Portfolio-Mapping-Standardizer/tree/main/archive/v1-desktop#readme).

## Limitations

* Rare edge cases (such as unusual date/age inputs or unmapped fields) can pass through with minimal normalization; verify critical tender lots manually.
* Verification relies on synthetic sample fixtures rather than an automated CI test suite.

## Author

**Andrii Didenko** — [GitHub](https://www.google.com/search?q=https://github.com/Andrew-ilunarity)
