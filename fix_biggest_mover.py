import sys
import re

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Update Biggest Mover query logic
old_biggest_mover = """        # 2. Biggest Mover logic
        max_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master")).scalar()
        prev_ranks = con.execute(text(\"\"\"
            SELECT player_id, ranking, ranking_date
            FROM rankings_master
            WHERE ranking_date = :d
        \"\"\"), {"d": max_date}).fetchall()"""

new_biggest_mover = """        # 2. Biggest Mover logic
        max_date = con.execute(text("SELECT MAX(ranking_date) FROM rankings_master WHERE source='tennismylife_official'")).scalar()
        prev_ranks = con.execute(text(\"\"\"
            SELECT player_id, ranking, ranking_date
            FROM rankings_master
            WHERE ranking_date = :d AND source='tennismylife_official'
        \"\"\"), {"d": max_date}).fetchall()"""

if old_biggest_mover in content:
    content = content.replace(old_biggest_mover, new_biggest_mover)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Biggest Mover logic updated in main.py")
else:
    print("Could not find the old Biggest Mover logic to replace.")
