# build_dataset.py
import pandas as pd
from features import extract_features

print("Loading cleaned URLs...")
df = pd.read_csv("urls_cleaned.csv")

# Optional: use a sample to run faster
# df = df.sample(n=50000, random_state=42)

print(f"Extracting features from {len(df)} URLs...")
print("This may take a few minutes...\n")

feature_rows = []
failed = 0

for i, url in enumerate(df['url']):
    try:
        feature_rows.append(extract_features(str(url)))
    except:
        feature_rows.append({})
        failed += 1

    # Progress update every 10,000 URLs
    if (i + 1) % 10000 == 0:
        print(f"  Processed {i+1}/{len(df)} URLs...")

# Combine features with labels
features_df = pd.DataFrame(feature_rows)
features_df['label'] = df['label'].values

# Drop rows with missing values
features_df = features_df.dropna()

# Save to file
features_df.to_csv("dataset_features.csv", index=False)

print(f"\n✅ Done!")
print(f"✅ Total rows    : {len(features_df)}")
print(f"✅ Total features: {len(features_df.columns) - 1}")
print(f"⚠️  Failed URLs  : {failed}")
print(f"\nFeature columns:")
print([c for c in features_df.columns if c != 'label'])