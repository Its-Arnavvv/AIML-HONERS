from pathlib import Path
from src.part_a_oop import SensorStream, VibrationAsset
from src.part_b_ml import train_rul_model
from src.part_c_numpy import compute_signal_features, generate_synthetic_vibration_csvs
from src.part_d_storage import save_model_artifact, write_model_report
from src.part_e_pyspark import summarize_by_asset


def main():
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    outputs_dir = base_dir / "outputs"

    generate_synthetic_vibration_csvs(data_dir)

    streams = [
        SensorStream("accelerometer", data_dir / "accelerometer_vibration.csv"),
        SensorStream("bearing", data_dir / "bearing_vibration.csv"),
        SensorStream("turbine", data_dir / "turbine_vibration.csv"),
    ]
    for st in streams:
        st.load()

    asset = VibrationAsset("FLEET-01", streams)
    raw_df = asset.combine_streams()
    feat_df = compute_signal_features(raw_df)

    model, metrics = train_rul_model(feat_df)
    save_model_artifact(model, outputs_dir / "rul_model.joblib")
    write_model_report(metrics, feat_df, outputs_dir / "model_report.txt")

    summary_df = summarize_by_asset(feat_df)
    print("\n=== Asset Summary ===")
    print(summary_df.to_string(index=False))
    print("\n=== RUL Model Metrics ===")
    print(metrics)


if __name__ == "__main__":
    main()