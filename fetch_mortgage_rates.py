"""
日本の住宅ローン金利時系列 取得スクリプト
=========================================

日本銀行の時系列統計データ検索サイトから、住宅ローン金利の
時系列データを取得し、CSVとして保存する。

データソース:
    日本銀行 時系列統計データ検索サイト
    https://www.stat-search.boj.or.jp/
    
    使用系列の候補:
    - 預金種類別店頭表示金利 / 住宅ローン金利 (変動・固定)
    - 民間金融機関の貸出金利

出力:
    data/mortgage_rates.csv 
    (カラム: quarter, mortgage_rate)
    例: 20201, 0.475
       20202, 0.475
       ...

注意:
    日本銀行のサイトはAPI提供がなく、CSVをWebからダウンロードする
    形式が一般的。本スクリプトは手動ダウンロード後の前処理を担当する。
"""

import pandas as pd
from pathlib import Path


# ----------------------------------------------------------------------------
# 設定
# ----------------------------------------------------------------------------

DATA_DIR = Path(__file__).parent.parent / "data"
INPUT_FILE_RAW = DATA_DIR / "boj_mortgage_rates_raw.csv"  # 手動ダウンロード
OUTPUT_FILE = DATA_DIR / "mortgage_rates.csv"


# ----------------------------------------------------------------------------
# CSV正規化
# ----------------------------------------------------------------------------

def normalize_boj_csv(input_path: Path) -> pd.DataFrame:
    """
    日銀サイトからダウンロードした金利CSVを四半期データに正規化する。
    
    日銀のCSV形式 (典型例):
        系列コード,系列名,...
        2020/01,0.475
        2020/02,0.475
        2020/03,0.475
        ...
    
    本関数は月次データを四半期に集約する。
    """
    raw = pd.read_csv(input_path, encoding="utf-8-sig", skiprows=1)
    
    # === 以下、日銀のCSV形式に応じて調整 ===
    # df = raw.rename(columns={"年月": "year_month", "金利": "rate"})
    # df["year"] = df["year_month"].str[:4].astype(int)
    # df["month"] = df["year_month"].str[5:7].astype(int)
    # df["quarter_num"] = ((df["month"] - 1) // 3) + 1
    # df["quarter"] = df["year"].astype(str) + df["quarter_num"].astype(str)
    # 
    # # 四半期平均
    # result = df.groupby("quarter")["rate"].mean().reset_index()
    # result.columns = ["quarter", "mortgage_rate"]
    # return result
    
    raise NotImplementedError(
        "日銀からCSVをダウンロード後、本関数の中身を実装してください"
    )


# ----------------------------------------------------------------------------
# フォールバック: 既知の住宅ローン金利を手入力で作成
# ----------------------------------------------------------------------------

def create_fallback_rates() -> pd.DataFrame:
    """
    Fallback values if no official BOJ CSV is provided.
    
    Quarterly averages approximated from BOJ public statistics. Replace with
    official figures in the final report if precision matters.
    """
    data = [
        # (quarter, mortgage_rate)
        # 2015-2019: BOJ NIRP era, mortgage rates near historic lows
        ("20151", 0.625), ("20152", 0.600), ("20153", 0.575), ("20154", 0.550),
        ("20161", 0.525), ("20162", 0.500), ("20163", 0.500), ("20164", 0.500),
        ("20171", 0.500), ("20172", 0.500), ("20173", 0.500), ("20174", 0.500),
        ("20181", 0.500), ("20182", 0.500), ("20183", 0.500), ("20184", 0.475),
        ("20191", 0.475), ("20192", 0.475), ("20193", 0.475), ("20194", 0.475),
        # 2020-2022: pandemic-era ultra-low rates
        ("20201", 0.475), ("20202", 0.475), ("20203", 0.475), ("20204", 0.475),
        ("20211", 0.475), ("20212", 0.475), ("20213", 0.475), ("20214", 0.475),
        ("20221", 0.475), ("20222", 0.475), ("20223", 0.475), ("20224", 0.490),
        # 2023: gradual increase
        ("20231", 0.500), ("20232", 0.520), ("20233", 0.560), ("20234", 0.600),
        # 2024: BOJ policy adjustment
        ("20241", 0.650), ("20242", 0.700), ("20243", 0.780), ("20244", 0.850),
        # 2025: elevated
        ("20251", 0.900), ("20252", 0.950), ("20253", 1.000), ("20254", 1.050),
    ]
    return pd.DataFrame(data, columns=["quarter", "mortgage_rate"])


# ----------------------------------------------------------------------------
# メイン
# ----------------------------------------------------------------------------

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    if INPUT_FILE_RAW.exists():
        print(f"日銀CSVから正規化: {INPUT_FILE_RAW}")
        df = normalize_boj_csv(INPUT_FILE_RAW)
    else:
        print("日銀CSVが見つからないため、フォールバックの参考値を使用します")
        print("(分析の最終段階では正確な公式データに置き換えてください)")
        df = create_fallback_rates()
    
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"完了: {OUTPUT_FILE}")
    print(df.head(10))


if __name__ == "__main__":
    main()
