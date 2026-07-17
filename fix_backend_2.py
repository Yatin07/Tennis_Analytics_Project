import sys
import re

file_path = r'e:\Project\Backend\main.py'
with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Biggest mover
old_mover_str = 'prev_dict = {f"{r[0]} {r[1]}".strip().lower(): int(r[2]) for r in prev_ranks if str(r[2]).isdigit()}'
new_mover_str = 'prev_dict = {f"{r[0]} {r[1]}".strip().lower(): int(float(r[2])) for r in prev_ranks if r[2] and str(r[2]).replace(".", "").isdigit()}'
content = content.replace(old_mover_str, new_mover_str)

# Fix 2: Cast stats
old_stats = '''                try: svpt += int(m[4])
                except: pass
                try: svgms += int(m[5])
                except: pass
                try: first_won += int(m[6])
                except: pass
                try: second_won += int(m[7])
                except: pass
                try: first_in += int(m[8])
                except: pass
                try: aces += int(m[9])
                except: pass
                try: bpsaved += int(m[10])
                except: pass
                try: bpfaced += int(m[11])
                except: pass
                
                # return stats (opponent serve)
                try: retpt += int(m[12]) - (int(m[14]) + int(m[15]))  # approx return pts won
                except: pass
                try: retgms += int(m[13])
                except: pass
            else:
                losses += 1
                if surface in surface_losses: surface_losses[surface] += 1
                
                # server stats (loser)
                try: svpt += int(m[12])
                except: pass
                try: svgms += int(m[13])
                except: pass
                try: first_won += int(m[14])
                except: pass
                try: second_won += int(m[15])
                except: pass
                try: first_in += int(m[16])
                except: pass
                try: aces += int(m[17])
                except: pass
                try: bpsaved += int(m[18])
                except: pass
                try: bpfaced += int(m[19])
                except: pass
                
                # return stats
                try: retpt += int(m[4]) - (int(m[6]) + int(m[7]))
                except: pass
                try: retgms += int(m[5])'''

new_stats = '''                try: svpt += int(float(m[4]))
                except: pass
                try: svgms += int(float(m[5]))
                except: pass
                try: first_won += int(float(m[6]))
                except: pass
                try: second_won += int(float(m[7]))
                except: pass
                try: first_in += int(float(m[8]))
                except: pass
                try: aces += int(float(m[9]))
                except: pass
                try: bpsaved += int(float(m[10]))
                except: pass
                try: bpfaced += int(float(m[11]))
                except: pass
                
                # return stats (opponent serve)
                try: retpt += int(float(m[12])) - (int(float(m[14])) + int(float(m[15])))  # approx return pts won
                except: pass
                try: retgms += int(float(m[13]))
                except: pass
            else:
                losses += 1
                if surface in surface_losses: surface_losses[surface] += 1
                
                # server stats (loser)
                try: svpt += int(float(m[12]))
                except: pass
                try: svgms += int(float(m[13]))
                except: pass
                try: first_won += int(float(m[14]))
                except: pass
                try: second_won += int(float(m[15]))
                except: pass
                try: first_in += int(float(m[16]))
                except: pass
                try: aces += int(float(m[17]))
                except: pass
                try: bpsaved += int(float(m[18]))
                except: pass
                try: bpfaced += int(float(m[19]))
                except: pass
                
                # return stats
                try: retpt += int(float(m[4])) - (int(float(m[6])) + int(float(m[7])))
                except: pass
                try: retgms += int(float(m[5]))'''

content = content.replace(old_stats, new_stats)

# Fix 3: Trajectory month grouping
old_traj = '''        traj_query = text("""
            SELECT ranking_date, ranking, source
            FROM rankings_master
            WHERE player_id = :pid
            ORDER BY ranking_date DESC
            LIMIT 12
        """)
        traj_rows = con.execute(traj_query, {"pid": player_id}).fetchall()
        
        trajectory = []
        for r in reversed(traj_rows):
            date_str = str(r[0])'''

new_traj = '''        traj_query = text("""
            SELECT ranking_date, ranking, source
            FROM rankings_master
            WHERE player_id = :pid
            ORDER BY ranking_date DESC
        """)
        traj_rows = con.execute(traj_query, {"pid": player_id}).fetchall()
        
        trajectory = []
        seen_months = set()
        
        filtered_rows = []
        for r in traj_rows:
            date_str = str(r[0])
            if len(date_str) >= 6:
                month_key = date_str[:6]
                if month_key not in seen_months:
                    seen_months.add(month_key)
                    filtered_rows.append(r)
            if len(filtered_rows) == 12:
                break
                
        for r in reversed(filtered_rows):
            date_str = str(r[0])'''

content = content.replace(old_traj, new_traj)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Fix applied successfully.")
