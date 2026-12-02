import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_COLS = [
    "vib_x",
    "vib_y",
    "temp_c",
    "rms_vib",
    "peak_to_peak",
    "signal_energy",
    "rolling_rms",
    "rolling_rms_std",
    "temp_norm",
]


def train_rul_model(df, random_state=42):
    X = df[FEATURE_COLS]
    y = df["rul"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=random_state
    )

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("rf", RandomForestRegressor(n_estimators=150, random_state=random_state)),
        ]
    )
    model.fit(X_train, y_train)
    preds = np.clip(model.predict(X_test), 0.0, None)

    rmse = float(np.sqrt(mean_squared_error(y_test, preds)))
    mae = float(mean_absolute_error(y_test, preds))
    r2 = float(r2_score(y_test, preds))

    metrics = {
        "rmse": round(rmse, 3),
        "mae": round(mae, 3),
        "r2": round(r2, 3),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
    }
    return model, metrics