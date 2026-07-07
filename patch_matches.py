import pandas as pd

file_path = r'e:\Project\tennis\csv\matches_master_updated.csv'
df = pd.read_csv(file_path, dtype=str)

# Find rows where loser_name is Alejandro Davidovich Fokina and loser_id is null
mask = df['loser_id'].isna() & (df['loser_name'] == 'Alejandro Davidovich Fokina')
count = mask.sum()

if count > 0:
    df.loc[mask, 'loser_id'] = 'DH50'
    print(f"Patched {count} rows with missing loser_id for Alejandro Davidovich Fokina.")
    
    # Save back
    df.to_csv(file_path, index=False)
    print("Saved patched matches.")
else:
    print("No rows needed patching.")

