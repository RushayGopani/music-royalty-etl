import os
import random
from datetime import datetime, timedelta
import pandas as pd
from faker import Faker

fake = Faker()
random.seed(42)

os.makedirs("raw_data", exist_ok=True)

ARTISTS = [
    ("Aarav Mehta", "USAT22600001", "Midnight Echoes"),
    ("Maya Lin", "GBAYE2600042", "Neon Skyline"),
    ("Carlos Vega", "USRC12600119", "Sunlit Roads"),
    ("Elena Novak", "DEUM72600205", "Paper Planes"),
    ("Devon Brooks", "USAT22600388", "Velvet Rain"),
    ("Priya Nair", "INB012600412", "Monsoon Drive"),
    ("Liam O'Connor", "IEAC12600501", "Harbor Lights"),
    ("Sofia Rossi", "ITB002600673", "Golden Hour"),
]

COUNTRIES = ["US", "GB", "DE", "IN", "CA", "FR", "AU", "BR"]
CURRENCIES = ["USD", "EUR", "GBP"]


def random_date(start_str="2026-01-01", end_str="2026-10-31"):
    start = datetime.strptime(start_str, "%Y-%m-%d")
    end = datetime.strptime(end_str, "%Y-%m-%d")
    return start + timedelta(days=random.randint(0, (end - start).days))


def generate_distrokid(n=250):
    rows = []
    for _ in range(n):
        artist, isrc, title = random.choice(ARTISTS)
        streams = random.randint(100, 25000)
        payout = round(streams * random.uniform(0.0028, 0.0045), 4)
        date_val = random_date().strftime("%m/%d/%Y")
        country = random.choice(COUNTRIES)

        roll = random.random()
        if roll < 0.03:
            isrc = ""
        elif roll < 0.06:
            payout = -abs(payout)
        elif roll < 0.08:
            isrc = "INVALID123"
        elif roll < 0.10:
            date_val = "2026-13-45"

        rows.append({
            "Reporting Month": date_val,
            "Artist": artist,
            "Title": title,
            "ISRC": isrc,
            "Store": random.choice(["Spotify", "Apple Music", "YouTube Music", "Amazon"]),
            "Country of Sale": country,
            "Quantity": streams,
            "Earnings (USD)": payout,
        })

    df = pd.DataFrame(rows)
    df = pd.concat([df, df.sample(8, random_state=1)], ignore_index=True)
    df.to_csv("raw_data/distrokid_raw.csv", index=False)
    print(f"Created raw_data/distrokid_raw.csv ({len(df)} rows)")


def generate_tunecore(n=220):
    rows = []
    for _ in range(n):
        artist, isrc, title = random.choice(ARTISTS)
        streams = random.randint(50, 18000)
        currency = random.choice(CURRENCIES)
        payout = round(streams * random.uniform(0.0025, 0.0050), 4)
        date_val = random_date().strftime("%b %Y")
        country = random.choice(COUNTRIES)

        roll = random.random()
        if roll < 0.04:
            country = None
        elif roll < 0.07:
            payout = -abs(payout)
        elif roll < 0.10:
            isrc = None

        rows.append({
            "Sales Period": date_val,
            "Artist Name": artist,
            "Song Name": title,
            "Track ISRC": isrc,
            "Digital Store": random.choice(["Spotify", "TikTok", "Apple Music", "Deezer"]),
            "Territory": country,
            "Units": streams,
            "Currency": currency,
            "Net Royalty": payout,
        })

    df = pd.DataFrame(rows)
    df = pd.concat([df, df.sample(6, random_state=2)], ignore_index=True)
    df.to_excel("raw_data/tunecore_raw.xlsx", index=False)
    print(f"Created raw_data/tunecore_raw.xlsx ({len(df)} rows)")


def generate_apple_music(n=200):
    rows = []
    for _ in range(n):
        artist, isrc, title = random.choice(ARTISTS)
        streams = random.randint(200, 30000)
        payout = round(streams * random.uniform(0.0060, 0.0090), 4)
        date_val = random_date().strftime("%Y-%m-%d")
        country = random.choice(COUNTRIES)
        currency = random.choice(["USD", "EUR"])

        roll = random.random()
        if roll < 0.03:
            payout = 0.0
        elif roll < 0.06:
            isrc = "BAD-ISRC"
        elif roll < 0.09:
            streams = -streams

        rows.append({
            "period_start": date_val,
            "performer": artist,
            "track_title": title,
            "isrc_code": isrc,
            "country_code": country,
            "stream_count": streams,
            "payout_currency": currency,
            "royalty_amount": payout,
        })

    df = pd.DataFrame(rows)
    df = pd.concat([df, df.sample(5, random_state=3)], ignore_index=True)
    df.to_csv("raw_data/apple_music_raw.csv", index=False)
    print(f"Created raw_data/apple_music_raw.csv ({len(df)} rows)")


if __name__ == "__main__":
    generate_distrokid()
    generate_tunecore()
    generate_apple_music()
    print("Done! All synthetic royalty statements generated in raw_data/.")