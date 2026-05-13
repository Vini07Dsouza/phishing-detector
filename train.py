# train.py
import pandas as pd
import pickle
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# ── 1. Load Dataset ───────────────────────────────────────
print("Loading dataset...")
df = pd.read_csv("dataset_features.csv")
print(f"✅ Loaded {len(df)} rows, {len(df.columns)-1} features")

# ── 2. Split Features and Labels ─────────────────────────
X = df.drop("label", axis=1)
y = df["label"]

print(f"\nLabel distribution:")
print(f"  Legit    (0): {(y==0).sum()}")
print(f"  Phishing (1): {(y==1).sum()}")

# ── 3. Train/Test Split ───────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,       # 80% train, 20% test
    random_state=42,
    stratify=y           # keeps label ratio balanced
)

print(f"\nTraining samples : {len(X_train)}")
print(f"Testing samples  : {len(X_test)}")

# ── 4. Train the Model ────────────────────────────────────
print("\nTraining Random Forest model...")
print("Please wait, this may take 2-5 minutes...\n")

model = RandomForestClassifier(
    n_estimators=100,    # number of trees
    max_depth=None,      # let trees grow fully
    random_state=42,
    n_jobs=-1,           # use all CPU cores
    class_weight='balanced'  # handles imbalanced data
)

model.fit(X_train, y_train)
print("✅ Model trained!")

# ── 5. Evaluate the Model ─────────────────────────────────
print("\nEvaluating model...")
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print(f"\n{'='*50}")
print(f"  ACCURACY  : {accuracy:.2%}")
print(f"{'='*50}")

print("\nDetailed Report:")
print(classification_report(
    y_test, y_pred,
    target_names=["Legitimate", "Phishing"]
))

# ── 6. Confusion Matrix ───────────────────────────────────
cm = confusion_matrix(y_test, y_pred)
disp = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["Legitimate", "Phishing"]
)
disp.plot(cmap="Blues")
plt.title("Confusion Matrix")
plt.savefig("confusion_matrix.png")
print("✅ Confusion matrix saved as confusion_matrix.png")

# ── 7. Feature Importance ─────────────────────────────────
print("\nTop 10 Most Important Features:")
importance = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values(ascending=False)

for feat, score in importance.head(10).items():
    bar = '█' * int(score * 200)
    print(f"  {feat:25} {bar} {score:.4f}")

# Plot feature importance
importance.head(10).plot(kind='barh', figsize=(10,6))
plt.title("Top 10 Feature Importances")
plt.xlabel("Importance Score")
plt.tight_layout()
plt.savefig("feature_importance.png")
print("✅ Feature importance saved as feature_importance.png")

# ── 8. Save the Model ─────────────────────────────────────
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("\n✅ Model saved as model.pkl")
print("\n🎉 Training complete! Ready for Step 5.")