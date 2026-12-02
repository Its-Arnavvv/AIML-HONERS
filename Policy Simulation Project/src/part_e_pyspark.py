def summarize_by_asset(df):
    grouped = (
        df.groupby("asset_id", as_index=False)
        .agg(
            total_cycles=("cycle", "count"),
            max_rms_vib=("rms_vib", "max"),
            avg_temp_c=("temp_c", "mean"),
            min_rul=("rul", "min"),
        )
    )
    grouped["avg_temp_c"] = grouped["avg_temp_c"].round(2)
    grouped["max_rms_vib"] = grouped["max_rms_vib"].round(4)
    return grouped