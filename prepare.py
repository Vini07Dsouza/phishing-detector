# prepare.py
import pandas as pd

df = pd.read_csv("phishing_site_urls.csv")

# Rename columns to standard names
df.columns = ['url', 'label']

# Convert labels to numbers
df['label'] = df['label'].map({'good': 0, 'bad': 1})

# Drop any missing values
df = df.dropna()

# Check result
print(f"✅ Total URLs   : {len(df)}")
print(f"✅ Phishing (1) : {df['label'].sum()}")
print(f"✅ Legit    (0) : {(df['label'] == 0).sum()}")
print(f"\nFirst 5 rows after cleanup:")
print(df.head())

# Save cleaned version
df.to_csv("urls_cleaned.csv", index=False)
print("\n✅ Saved as urls_cleaned.csv — Ready for Step 3!")