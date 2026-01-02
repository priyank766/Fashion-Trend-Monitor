import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import joblib
import os


def classify_trends():
    input_file = "data/hashtag_trends.csv"
    model_path = "models/trend_classifier.pkl"
    output_predictions_file = "data/predicted_trends.csv"
    retraining_threshold = 0.8  # Accuracy threshold to trigger retraining

    if not os.path.exists("models"):
        os.makedirs("models")

    df = pd.read_csv(input_file)

    def get_trend_label(change_ratio):
        if change_ratio > 0.3:
            return "Rising"
        elif change_ratio < -0.3:
            return "Falling"
        else:
            return "Stable"

    df["trend_label"] = df["change_ratio"].apply(get_trend_label)

    features = ["avg_likes", "avg_comments", "post_count"]
    target = "trend_label"

    X = df[features]
    y = df[target]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = None
    if os.path.exists(model_path):
        print("Loading existing model.")
        model = joblib.load(model_path)
        y_pred_existing = model.predict(X_test)
        existing_model_accuracy = accuracy_score(y_test, y_pred_existing)
        print(f"Existing model accuracy: {existing_model_accuracy}")
        print("Classification Report for existing model:")
        print(classification_report(y_test, y_pred_existing, zero_division=0))

        if existing_model_accuracy < retraining_threshold:
            print("Existing model performance is below threshold. Retraining...")
            model = None

    if model is None:
        print("Training a new model with hyperparameter tuning.")

        param_grid = {
            "n_estimators": [50, 100],
            "max_depth": [5, 10, 15],
            "min_samples_leaf": [5, 10],
            "min_samples_split": [10, 15],
        }

        rf = RandomForestClassifier(random_state=42, class_weight="balanced")

        grid_search = GridSearchCV(
            estimator=rf, param_grid=param_grid, cv=3, n_jobs=-1, verbose=2
        )
        grid_search.fit(X_train, y_train)

        model = grid_search.best_estimator_

        print(f"Best parameters found: {grid_search.best_params_}")

        y_pred_new = model.predict(X_test)
        new_model_accuracy = accuracy_score(y_test, y_pred_new)
        print(f"New model accuracy: {new_model_accuracy}")
        print("Classification Report for new model:")
        print(classification_report(y_test, y_pred_new, zero_division=0))

        joblib.dump(model, model_path)
        print(f"New model saved to {model_path}")

    df["predicted_trend"] = model.predict(X)
    df.to_csv(output_predictions_file, index=False)
    print(f"Predictions saved to {output_predictions_file}")


if __name__ == "__main__":
    classify_trends()
