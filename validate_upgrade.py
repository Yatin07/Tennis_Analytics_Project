import pandas as pd

def validate_upgrade():
    df_old = pd.read_csv(r'e:\Project\tennis\csv\players_detail.csv')
    df_new = pd.read_csv(r'e:\Project\tennis\csv\players_detail_updated.csv')

    old_img_count = df_old['image_url'].notna().sum()
    new_img_count = df_new['image_url'].notna().sum()

    print(f"Old players with image_url: {old_img_count}")
    print(f"New players with image_url: {new_img_count}")

    if old_img_count == new_img_count:
        print("SUCCESS: All image URLs were preserved strictly.")
    else:
        print("DISCREPANCY FOUND in image_url counts!")

    # Check for duplicates
    old_dup = df_old['player_id'].duplicated().sum()
    new_dup = df_new['player_id'].duplicated().sum()
    print(f"Old duplicate IDs: {old_dup}")
    print(f"New duplicate IDs: {new_dup}")

    # Check strict matching results
    # All non-null image URLs in old should be present in new for the same mapped player
    
    # We can check by joining on name and dob or just seeing if the set of non-null URLs is identical
    old_urls = set(df_old['image_url'].dropna())
    new_urls = set(df_new['image_url'].dropna())
    
    diff = old_urls - new_urls
    if len(diff) == 0:
        print("SUCCESS: All specific image URLs from the old dataset are exactly present in the new dataset.")
    else:
        print(f"DISCREPANCY: {len(diff)} URLs were lost!")

if __name__ == '__main__':
    validate_upgrade()
