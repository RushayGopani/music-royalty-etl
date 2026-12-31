import os
import re
import sqlite3
import pandas as pd

os.makedirs("output", exist_ok=True)

# Fixed FX rates to standardize payouts to USD
FX_RATES = {
    "USD": 1.0,
    "EUR": 1.08,
    "GBP": 1.27,
}

ISRC_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{3}\d{7}$")


def load_and_standardize():
    # 1. DistroKid CSV
    dk = pd.read_csv("raw_data/distrokid_raw.csv")
    dk = dk.rename(columns={
        "Reporting Month": "period_raw",
        "Artist": "artist",
        "Title": "track_title",
        "ISRC": "isrc",
        "Store": "store",
        "Country of Sale": "country",
        "Quantity": "streams",
        "Earnings (USD)": "royalty_amount",
    })
    dk["currency"] = "USD"
    dk["distributor"] = "DistroKid"

    # 2. TuneCore Excel
    tc = pd.read_excel("raw_data/tunecore_raw.xlsx")
    tc = tc.rename(columns={
        "Sales Period": "period_raw",
        "Artist Name": "artist",
        "Song Name": "track_title",
        "Track ISRC": "isrc",
        "Digital Store": "store",
        "Territory": "country",
        "Units": "streams",
        "Currency": "currency",
        "Net Royalty": "royalty_amount",
    })
    tc["distributor"] = "TuneCore"

    # 3. Apple Music CSV
    am = pd.read_csv("raw_data/apple_music_raw.csv")
    am = am.rename(columns={
        "period_start": "period_raw",
        "performer": "artist",
        "track_title": "track_title",
        "isrc_code": "isrc",
        "country_code": "country",
        "stream_count": "streams",
        "payout_currency": "currency",
        "royalty_amount": "royalty_amount",
    })
    am["store"] = "Apple Music"
    am["distributor"] = "Apple Music"

    cols = [
        "distributor", "period_raw", "artist", "track_title",
        "isrc", "store", "country", "streams", "currency", "royalty_amount"
    ]
    return pd.concat([dk[cols], tc[cols], am[cols]], ignore_index=True)


def validate_and_clean(df):
    df = df.copy()

    # Standardize text fields
    df["isrc"] = df["isrc"].fillna("").astype(str).str.strip().str.upper()
    df["country"] = df["country"].fillna("").astype(str).str.strip().str.upper()
    df["currency"] = df["currency"].fillna("USD").astype(str).str.strip().str.upper()

    # Parse dates safely
    df["reporting_date"] = pd.to_datetime(df["period_raw"], errors="coerce")

    # Convert currency to USD
    df["fx_rate"] = df["currency"].map(FX_RATES)
    df["royalty_usd"] = (df["royalty_amount"] * df["fx_rate"]).round(4)

    # Identify exact duplicates
    dup_mask = df.duplicated(
        subset=["distributor", "period_raw", "artist", "track_title", "isrc", "store", "country", "streams", "royalty_amount"],
        keep="first"
    )

    reasons = []
    for idx, row in df.iterrows():
        row_issues = []
        if dup_mask.loc[idx]:
            row_issues.append("Duplicate row")
        if not row["isrc"]:
            row_issues.append("Missing ISRC")
        elif not ISRC_PATTERN.match(row["isrc"]):
            row_issues.append("Malformed ISRC")
        if pd.isna(row["reporting_date"]):
            row_issues.append("Invalid reporting date")
        if not row["country"]:
            row_issues.append("Missing country")
        if pd.isna(row["fx_rate"]):
            row_issues.append("Unsupported currency")
        if pd.isna(row["streams"]) or row["streams"] <= 0:
            row_issues.append("Non-positive stream count")
        if pd.isna(row["royalty_amount"]) or row["royalty_amount"] <= 0:
            row_issues.append("Zero or negative royalty payout")

        reasons.append("; ".join(row_issues))

    df["failure_reason"] = reasons

    exceptions_df = df[df["failure_reason"] != ""].copy()
    clean_df = df[df["failure_reason"] == ""].copy()
    clean_df["reporting_date"] = clean_df["reporting_date"].dt.strftime("%Y-%m-%d")
    clean_df = clean_df.drop(columns=["period_raw", "fx_rate", "failure_reason"])

    return clean_df, exceptions_df


def save_outputs(clean_df, exceptions_df):
    # Save Parquet & CSV
    clean_df.to_parquet("output/clean_royalties.parquet", index=False)
    clean_df.to_csv("output/clean_royalties.csv", index=False)
    exceptions_df.to_csv("output/exceptions_report.csv", index=False)

    # Save to SQLite database
    conn = sqlite3.connect("output/royalties.db")
    clean_df.to_sql("clean_royalties", conn, if_exists="replace", index=False)
    exceptions_df.to_sql("royalty_exceptions", conn, if_exists="replace", index=False)
    conn.close()

    total = len(clean_df) + len(exceptions_df)
    print(f"Total rows ingested : {total}")
    print(f"Clean rows saved    : {len(clean_df)}")
    print(f"Exceptions flagged  : {len(exceptions_df)}")
    print("\nSaved files inside output/:")
    print(" - output/clean_royalties.parquet")
    print(" - output/clean_royalties.csv")
    print(" - output/exceptions_report.csv")
    print(" - output/royalties.db")


if __name__ == "__main__":
    raw_combined = load_and_standardize()
    clean_df, exceptions_df = validate_and_clean(raw_combined)
    save_outputs(clean_df, exceptions_df)