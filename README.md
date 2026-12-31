\# Automated Music Royalty Statement ETL \& Validator



A Python (`pandas`) and SQL (`sqlite3`) pipeline that ingests messy, multi-format music royalty statements from different distributors (DistroKid, TuneCore, Apple Music), standardizes schemas and currencies, runs automated data quality checks, and separates clean records from flagged anomalies.



\## Key Features

\- \*\*Multi-Format Ingestion:\*\* Reads heterogeneous `.csv` and `.xlsx` royalty statements with varying column names and date formats.

\- \*\*Schema \& Currency Standardization:\*\* Maps distributor-specific fields into one unified schema and converts `EUR` and `GBP` payouts to `USD`.

\- \*\*Automated Data Quality Checks:\*\* Flags duplicate rows, missing/malformed ISRC codes (regex validation), invalid reporting dates, missing territories, unsupported currencies, non-positive stream counts, and zero/negative royalty payouts.

\- \*\*Dual Output \& SQL Analytics:\*\* Exports validated data to both `.parquet` and `sqlite3` (`output/royalties.db`), alongside a detailed `output/exceptions\_report.csv` explaining why each rejected row failed.



\## Project Structure

```text

music-royalty-etl/

├── raw\_data/              # Synthetic messy distributor CSV \& Excel statements

├── output/                # Clean Parquet/CSV, SQLite DB, \& Exceptions Report

├── generate\_data.py       # Generates realistic messy royalty statements

├── etl\_validator.py       # ETL, schema mapping, validation, \& DB loader

└── analytics\_queries.sql  # SQL queries for revenue \& anomaly reporting

