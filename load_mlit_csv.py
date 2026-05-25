"""
MLIT Real Estate Library CSV loader (English-output version)
==============================================================

Reads a CSV file downloaded directly from the MLIT Real Estate Information
Library website (https://www.reinfolib.mlit.go.jp/) and normalizes it into
the English-column schema used by the analysis notebook. Municipality names
are romanized.

Usage:
    python scripts/load_mlit_csv.py <input_csv_path> [--years 2020 2025]
"""

import sys
import argparse
from pathlib import Path
import re

import pandas as pd
import numpy as np

sys.path.append(str(Path(__file__).parent))
from romaji_mapping import (
    MUNICIPALITY_ROMAJI,
    PRICE_INFO_TYPE_EN,
    RENOVATION_EN,
    TRANSACTION_CIRCUMSTANCES_EN,
)


COLUMN_MAPPING = {
    "種類":                       "type_jp",
    "価格情報区分":               "price_info_type_jp",
    "市区町村コード":             "municipality_code",
    "都道府県名":                 "prefecture_jp",
    "市区町村名":                 "municipality_jp",
    "地区名":                     "district_jp",
    "最寄駅：名称":               "nearest_station",
    "最寄駅：距離（分）":         "station_walk_min",
    "取引価格（総額）":           "price",
    "間取り":                     "layout",
    "面積（㎡）":                 "area_m2",
    "建築年":                     "building_year_raw",
    "建物の構造":                 "building_structure",
    "用途":                       "usage",
    "今後の利用目的":             "future_use",
    "都市計画":                   "city_planning",
    "建ぺい率（％）":             "building_coverage",
    "容積率（％）":               "floor_area_ratio",
    "取引時期":                   "transaction_period_jp",
    "改装":                       "renovation_jp",
    "取引の事情等":               "transaction_circumstances_jp",
}

ZEN_TO_HAN = str.maketrans(
    "０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ"
    "ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "abcdefghijklmnopqrstuvwxyz"
)


def normalize_zenkaku(s):
    """Normalize full-width characters to half-width."""
    if pd.isna(s):
        return s
    return str(s).translate(ZEN_TO_HAN)


def convert_building_year(s):
    """Convert building-year string to a Western year integer."""
    if pd.isna(s):
        return np.nan
    s = str(s).strip()
    if "戦前" in s:
        return 1944
    m = re.match(r"^(\d{4})年?$", s)
    if m:
        return int(m.group(1))
    era_offset = {"令和": 2018, "平成": 1988, "昭和": 1925, "大正": 1911}
    for era, offset in era_offset.items():
        m = re.match(rf"^{era}(\d+)年?", s)
        if m:
            return offset + int(m.group(1))
    return np.nan


def convert_transaction_period(s):
    """Convert '2023年第1四半期' -> ('20231', 2023, 1)."""
    if pd.isna(s):
        return np.nan, np.nan, np.nan
    s = str(s)
    m = re.match(r"^(\d{4})年第(\d)四半期", s)
    if m:
        year = int(m.group(1))
        q = int(m.group(2))
        return f"{year}{q}", year, q
    return np.nan, np.nan, np.nan


def convert_station_walk(s):
    """Convert walk-minute string to numeric minutes (handles special hour ranges)."""
    if pd.isna(s):
        return np.nan
    s = str(s).strip()
    try:
        return float(s)
    except ValueError:
        pass
    # Heuristic matching of typical special notations
    if "30分" in s and "60分" in s:
        return 45
    if "1H30" in s and "2H" in s:
        return 105
    if s.startswith("2H"):
        return 120
    if "1H" in s and "1H30" in s:
        return 75
    if "1H" in s:
        return 75
    return np.nan


def load_and_normalize(input_path: Path, year_range=None) -> pd.DataFrame:
    """Load MLIT CSV and convert to English schema with romanized municipality names."""
    try:
        raw = pd.read_csv(input_path, encoding="cp932", dtype={"面積（㎡）": str})
        print(f"Read OK (cp932): {len(raw):,} rows, {raw.shape[1]} columns")
    except UnicodeDecodeError:
        raw = pd.read_csv(input_path, encoding="utf-8-sig", dtype={"面積（㎡）": str})
        print(f"Read OK (utf-8-sig): {len(raw):,} rows, {raw.shape[1]} columns")
    
    if "種類" in raw.columns:
        before = len(raw)
        raw = raw[raw["種類"].str.contains("中古マンション", na=False)].copy()
        if before != len(raw):
            print(f"  Used-condo filter: {before:,} -> {len(raw):,}")
    
    rename_dict = {k: v for k, v in COLUMN_MAPPING.items() if k in raw.columns}
    df = raw.rename(columns=rename_dict)
    
    # Romanize municipality names
    if "municipality_jp" in df.columns:
        df["municipality"] = df["municipality_jp"].map(MUNICIPALITY_ROMAJI)
        unmapped_mask = df["municipality"].isnull() & df["municipality_jp"].notnull()
        if unmapped_mask.sum() > 0:
            unique_unmapped = df.loc[unmapped_mask, "municipality_jp"].unique()
            print(f"  [warning] {len(unique_unmapped)} municipality names could not be romanized:")
            for m in unique_unmapped[:10]:
                print(f"    {m}")
            df.loc[unmapped_mask, "municipality"] = df.loc[unmapped_mask, "municipality_jp"]
    
    parsed = df["transaction_period_jp"].apply(convert_transaction_period)
    df["transaction_quarter"] = parsed.apply(lambda x: x[0])
    df["transaction_year"] = parsed.apply(lambda x: x[1])
    
    if year_range is not None:
        start, end = year_range
        before = len(df)
        df = df[(df["transaction_year"] >= start) & (df["transaction_year"] <= end)].copy()
        print(f"  Year filter ({start}-{end}): {before:,} -> {len(df):,}")
    
    df["building_year"] = df["building_year_raw"].apply(convert_building_year)
    df["station_walk_min"] = df["station_walk_min"].apply(convert_station_walk)
    
    df["area_m2_clean"] = df["area_m2"].astype(str).str.replace(",", "", regex=False)
    df["area_m2_clean"] = df["area_m2_clean"].str.replace("㎡以上", "", regex=False)
    df["area_m2"] = pd.to_numeric(df["area_m2_clean"], errors="coerce")
    df = df.drop(columns=["area_m2_clean"])
    
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["layout"] = df["layout"].apply(normalize_zenkaku)
    df["building_structure"] = df["building_structure"].apply(normalize_zenkaku)
    
    if "price_info_type_jp" in df.columns:
        df["price_info_type"] = df["price_info_type_jp"].map(PRICE_INFO_TYPE_EN)
    if "renovation_jp" in df.columns:
        df["renovation"] = df["renovation_jp"].map(RENOVATION_EN)
    if "transaction_circumstances_jp" in df.columns:
        df["transaction_circumstances"] = df["transaction_circumstances_jp"].map(TRANSACTION_CIRCUMSTANCES_EN)
    
    df["transaction_id"] = np.arange(1, len(df) + 1)
    
    keep_cols = [
        "transaction_id", "transaction_year", "transaction_quarter",
        "municipality", "district_jp", "price", "area_m2", "building_year",
        "station_walk_min", "nearest_station", "layout", "building_structure",
        "renovation", "transaction_circumstances", "price_info_type",
    ]
    keep_cols = [c for c in keep_cols if c in df.columns]
    out = df[keep_cols].copy()
    # Rename district_jp to district (Japanese kept as-is; there are ~hundreds of
    # district names and romanizing them adds little value for the analysis)
    if "district_jp" in out.columns:
        out = out.rename(columns={"district_jp": "district"})
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Path to MLIT CSV")
    parser.add_argument("--years", nargs=2, type=int, metavar=("START", "END"),
                        help="Year filter, e.g. --years 2020 2025")
    parser.add_argument("--output", default=None, help="Output path")
    args = parser.parse_args()
    
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: file not found: {input_path}")
        sys.exit(1)
    
    output_path = Path(args.output) if args.output else (
        Path(__file__).parent.parent / "data" / "tokyo_used_mansion.csv"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    df = load_and_normalize(input_path, year_range=args.years)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    
    print(f"\nSaved to: {output_path}")
    print(f"Rows: {len(df):,}")
    print(f"\n[Year coverage]")
    print(df["transaction_year"].value_counts().sort_index())
    print(f"\n[Unique municipalities] {df['municipality'].nunique()}")
    print(f"\n[Missing rates]")
    for c in ["price", "area_m2", "building_year", "station_walk_min", "layout"]:
        if c in df.columns:
            miss = df[c].isnull().mean() * 100
            print(f"  {c}: {miss:.2f}%")
    print(f"\n[head]")
    print(df.head())


if __name__ == "__main__":
    main()
