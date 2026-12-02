from pathlib import Path
import joblib


def save_model_artifact(model, output_path):
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, target)
    return target


def write_model_report(metrics, df, report_path):
    target = Path(report_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    asset_summary = df.groupby("asset_id")["rul"].agg(["count", "min", "max"]).reset_index()
    lines = [
        "PREDICTIVE MAINTENANCE RUL MODEL REPORT",
        "======================================",
        f"Total Records : {len(df)}",
        f"Train Rows    : {metrics['train_rows']}",
        f"Test Rows     : {metrics['test_rows']}",
        f"RMSE (cycles) : {metrics['rmse']}",
        f"MAE (cycles)  : {metrics['mae']}",
        f"R2 Score      : {metrics['r2']}",
        "",
        "Asset RUL Summary:",
        asset_summary.to_string(index=False),
        "",
    ]
    target.write_text("\n".join(lines), encoding="utf-8")
    return target