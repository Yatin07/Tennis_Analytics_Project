import sys
import re

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

old_fallback = '''                try:
                    p_info = ast.literal_eval(top[0])
                    name = p_info.get('name', '')
                    lookup_name = name.lower()
                    p_match = con.execute(text("SELECT player_id FROM players WHERE LOWER(name_first || ' ' || name_last) = :nm LIMIT 1"), {"nm": lookup_name}).fetchone()
                    if p_match:
                        player_id = p_match[0]
                        player_row = con.execute(p_query, {"pid": player_id}).fetchone()
                except: pass'''

new_fallback = '''                try:
                    p_info = ast.literal_eval(top[0])
                    name = p_info.get('name', '')
                    
                    import unicodedata
                    def normalize_name(n):
                        if not n: return ""
                        n = unicodedata.normalize('NFKD', n).encode('ASCII', 'ignore').decode('utf-8')
                        return n.strip().lower().replace('-', ' ').replace('.', '')
                        
                    norm_target = normalize_name(name)
                    all_p = con.execute(text("SELECT player_id, name_first, name_last FROM players")).fetchall()
                    for p in all_p:
                        norm_db = normalize_name(f"{p[1]} {p[2]}")
                        if norm_db == norm_target:
                            player_row = con.execute(p_query, {"pid": p[0]}).fetchone()
                            break
                except: pass'''

content = content.replace(old_fallback, new_fallback)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Robust name matching implemented for #1 fallback.")
