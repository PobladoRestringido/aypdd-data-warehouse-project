#!/usr/bin/env python3
from pathlib import Path
import yfinance as yf
# Create data directory if it doesn't exist
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
# Download all available historical data
#vt = yf.Ticker("VT")
df = yf.download("VT", period="max", auto_adjust=True)
# Save to CSV
output_file = DATA_DIR / "VT.csv"
df.to_csv(output_file)
print(f"Saved {len(df)} rows to {output_file}")
print(f"Date range: {df.index.min()} -> {df.index.max()}")