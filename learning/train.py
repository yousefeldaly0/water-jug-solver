"""Model training and comparison for predicting remaining optimal action cost c*(n).
Split by CONFIG (GroupShuffleSplit) so the test set contains 100% unseen jug setups.
Models: LinearRegression, RandomForest, MLP Neural Network (Adam Gradient Descent).
"""
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from learning.features import FEATURE_NAMES


def train(csv="data/dataset.csv", out="models/mlp.joblib", compat_out="models/rf.joblib"):
    df = pd.read_csv(csv)
    X, y, groups = df[FEATURE_NAMES].values, df["label"].values, df["config"]
    tr, te = next(GroupShuffleSplit(test_size=0.2, random_state=42).split(X, y, groups))

    # MLP requires feature scaling — wrap in a Pipeline with StandardScaler
    mlp = Pipeline([
        ("scaler", StandardScaler()),
        ("mlp", MLPRegressor(
            hidden_layer_sizes=(128, 64, 32),   # 3-layer network
            activation="relu",                   # ReLU activation
            solver="adam",                       # Adam optimizer (Gradient Descent variant)
            max_iter=300,
            learning_rate_init=0.001,
            random_state=42,
            early_stopping=True,                 # stop when val loss stops improving
            validation_fraction=0.1,
            n_iter_no_change=15,
            verbose=False,
        ))
    ])

    models = {
        "LinearRegression": LinearRegression(),
        "RandomForest    ": RandomForestRegressor(
            n_estimators=100, min_samples_leaf=10, n_jobs=-1, random_state=42
        ),
        "MLP (Neural Net)": mlp,
    }

    print(f"\n{'Model':<20} {'MAE':>8} {'R²':>8}")
    print("-" * 40)
    results = {}
    for name, m in models.items():
        m.fit(X[tr], y[tr])
        pred = m.predict(X[te])
        mae = mean_absolute_error(y[te], pred)
        r2 = r2_score(y[te], pred)
        results[name] = (mae, r2)
        print(f"{name:<20} {mae:>8.3f} {r2:>8.3f}")

    best_name = min(results, key=lambda k: results[k][0])
    print(f"\nBest model: {best_name.strip()}  (MAE={results[best_name][0]:.3f}, R²={results[best_name][1]:.3f})")

    best_model = models[best_name]
    if hasattr(best_model, "set_params"):
        try:
            best_model.set_params(n_jobs=1)
        except ValueError:
            pass

    joblib.dump(best_model, out)
    print(f"Saved -> {out}")
    if compat_out and compat_out != out:
        joblib.dump(best_model, compat_out)
        print(f"Synced -> {compat_out}")
    return results


if __name__ == "__main__":
    train()
