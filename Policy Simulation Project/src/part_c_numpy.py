import numpy as np
import pandas as pd


def generate_synthetic_vibration_csvs(data_dir, seed=42):
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    configs = [
        ("accelerometer_vibration.csv", "ACC-01", 80, 1.15, 0.018),
        ("bearing_vibration.csv", "BRG-02", 80, 1.35, 0.022),
        ("turbine_vibration.csv", "TRB-03", 80, 1.05, 0.015),
    ]

    for filename, asset_id, max_cycles, base_amp, deg_rate in configs:
        cycles = np.arange(1, max_cycles + 1)
        t = np.linspace(0, 12 * np.pi, max_cycles)
        wear = np.exp(deg_rate * cycles) - 1.0
        vib_x = base_amp * np.sin(t) + wear * 1.4 + rng.normal(0, 0.12, size=max_cycles)
        vib_y = base_amp * np.cos(0.8 * t) + wear * 1.1 + rng.normal(0, 0.12, size=max_cycles)
        temp_c = 55.0 + 0.25 * cycles + wear * 8.0 + rng.normal(0, 0.8, size=max_cycles)
        rul = np.maximum(max_cycles - cycles, 0)

        df = pd.DataFrame(
            {
                "asset_id": asset_id,
                "cycle": cycles,
                "vib_x": np.round(vib_x, 4),
                "vib_y": np.round(vib_y, 4),
                "temp_c": np.round(temp_c, 2),
                "rul": rul,
            }
        )
        df.to_csv(data_path / filename, index=False)


def compute_signal_features(df, window=5):
    out = df.copy()
    vx = out["vib_x"].to_numpy(dtype=float)
    vy = out["vib_y"].to_numpy(dtype=float)
    temp = out["temp_c"].to_numpy(dtype=float)

    rms = np.sqrt(0.5 * (vx ** 2 + vy ** 2))
    peak_to_peak = np.abs(vx - vy)
    energy = vx ** 2 + vy ** 2

    rms_series = pd.Series(rms)
    rolling_rms = rms_series.rolling(window=window, min_periods=1).mean().to_numpy()
    rolling_std = rms_series.rolling(window=window, min_periods=1).std().fillna(0.0).to_numpy()
    temp_norm = (temp - np.mean(temp)) / (np.std(temp) + 1e-8)

    out["rms_vib"] = np.round(rms, 4)
    out["peak_to_peak"] = np.round(peak_to_peak, 4)
    out["signal_energy"] = np.round(energy, 4)
    out["rolling_rms"] = np.round(rolling_rms, 4)
    out["rolling_rms_std"] = np.round(rolling_std, 4)
    out["temp_norm"] = np.round(temp_norm, 4)
    return out