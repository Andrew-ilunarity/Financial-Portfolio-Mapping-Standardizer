# Archived Desktop Prototype (v1)

Earlier local build kept in `archive/v1-desktop/` for reference alongside the active Google Sheets workflow.

## Contents
- `app.py` — `CustomTkinter` desktop UI (refactored from `Program 2.2.py`) with a three-step flow: CSV selection and header-based SQL template matching, tabbed preview with lot counts, and export to `.parquet` or `.csv`[cite: 1, 2].
- `Dashboard.pbix` — Power BI prototype report wired to the consolidated table output (renamed from `Prototype (2).pbix`)[cite: 1].
- `input example.csv` — sample input CSV used to smoke-check parsing and template detection (formerly `Input format/Test.csv`)[cite: 1].
- `output example.parquet` — sample consolidated Parquet output produced for BI ingestion (formerly `Загальна.parquet`)[cite: 1].
- `config/` — optional display-name / mapping configuration (e.g., neutral template labels)[cite: 1, 2, 9].
- `scripts/` — per-source SQL transformation templates and a fallback query (`Creditor 1.sql`–`Creditor 5.sql`, `Unknown.sql`, or anonymized equivalents) executed via `DuckDB`[cite: 1, 2, 3, 4, 5, 6, 7, 8].

## How It Worked
1. **Ingestion & Matching:** `app.py` inspects CSV headers with `DuckDB` (`read_csv_auto`) and scores candidate `.sql` files in `scripts/` to pick a matching transformation template[cite: 1, 2].
2. **Transformation & Preview:** Selected files are grouped by template, parameterized into their SQL queries, combined with `UNION ALL`, and previewed in `ttk.Treeview` tabs (including distinct lot counts when a `Лот` column is present)[cite: 1, 2].
3. **Export & BI:** The combined query is written via `DuckDB` `COPY` to `.parquet` (or `.csv`), matching the schema expected by `Dashboard.pbix`[cite: 1, 2].
<img width="1280" height="615" alt="image" src="https://github.com/user-attachments/assets/0c14077d-f0fc-47ed-b2fd-49410944165b" />
<img width="1280" height="604" alt="image" src="https://github.com/user-attachments/assets/cc4406d2-f3c7-481c-9ada-56e87565bae0" />
<img width="1280" height="719" alt="image" src="https://github.com/user-attachments/assets/21db4779-8f2b-4a95-b9e4-b184810c7d1f" />
<img width="1280" height="723" alt="image" src="https://github.com/user-attachments/assets/b5380163-d2bf-4836-805d-ebe9e9a59963" />
<img width="1280" height="724" alt="image" src="https://github.com/user-attachments/assets/e28df9d9-8cfe-45f0-a316-f59e375ef93f" />

## Notes
- Paths in `app.py` expect `config/` and `scripts/` relative to the script directory; filenames with spaces (`input example.csv`, `output example.parquet`) should be quoted when referenced in SQL or CLI commands[cite: 1, 2].
- `Dashboard.pbix` may need its data-source path rebound to `output example.parquet` after moving the archive[cite: 1].

## Author
**Andrii Didenko** — [GitHub](https://github.com/Andrew-ilunarity)[cite: 10]
