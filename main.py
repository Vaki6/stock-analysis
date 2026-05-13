import pandas as pd
from pathlib import Path

def load_data(folder= Path("data")):
    dfs = []
    
    for file in Path(folder).glob("USA Intraday copy*.csv"):
        snapshot_date_raw = file.stem.split("copy")[-1].strip().lstrip("_")
        snapshot_date = snapshot_date_raw[:10]
        
        df = pd.read_csv(file)
        df["snapshot_date"] = pd.to_datetime(snapshot_date)
        
        dfs.append(df)
    
    return pd.concat(dfs, ignore_index=True)


def analyze_data(all_data):
    result = (
        all_data
        .sort_values("snapshot_date")
        .groupby("Symbol", as_index=False)
        .agg(
            start_date=("snapshot_date", "first"),
            start_price=("Price", "first"),
            end_date=("snapshot_date", "last"),
            end_price=("Price", "last"),
        )
    )

    result["pct_change"] = (
        (result["end_price"] - result["start_price"]) 
        / result["start_price"] * 100
    )

    return result


def save_top10(result, output_file="output/top_10_gainers.txt"):
    top_10 = result.nlargest(10, "pct_change")

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("symbol | start_date | start_price | end_date | end_price | pct_change\n")
        f.write("-" * 70 + "\n")

        for _, row in top_10.iterrows():
            f.write(
                f"{row['Symbol']} | "
                f"{row['start_date']} | "
                f"{row['start_price']:.2f} | "
                f"{row['end_date']} | "
                f"{row['end_price']:.2f} | "
                f"{row['pct_change']:.2f}\n"
            )

    print("Saved:", output_file)


def main():
    data = load_data()
    result = analyze_data(data)
    save_top10(result)


if __name__ == "__main__":
    main()