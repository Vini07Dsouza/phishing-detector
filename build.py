# build.py - Render runs this to train the model
import pandas as pd
import pickle
from sklearn.ensemble import RandomForestClassifier
from features import extract_features

print("Starting model training...")

# Download a small dataset directly
import urllib.request
url = "https://raw.githubusercontent.com/datasets/phishing-urls/main/data.csv"

feature_rows = []
labels = []

# Use the cleaned dataset if available
try:
    df = pd.read_csv("urls_cleaned.csv")
    print(f"Loaded {len(df)} URLs")
except:
    print("No dataset found!")
    exit()

# Sample 50000 rows to keep it fast
df = df.sample(n=min(50000, len(df)), random_state=42)

for i, row in df.iterrows():
    try:
        feature_rows.append(extract_features(str(row['url'])))
        labels.append(row['label'])
    except:
        pass

features_df = pd.DataFrame(feature_rows).dropna()
y = labels[:len(features_df)]

model = RandomForestClassifier(n_estimators=50, random_state=42, n_jobs=-1)
model.fit(features_df, y)

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model trained and saved!")