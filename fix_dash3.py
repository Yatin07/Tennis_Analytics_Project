import sys

## 1. Fix main.py (ORDER BY and matches count)
with open(r'e:\Project\Backend\main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix SQL Ordering
old_sql = """WHERE tourney_date LIKE :year AND (winner_id = :pid OR loser_id = :pid)
        """)"""
new_sql = """WHERE tourney_date LIKE :year AND (winner_id = :pid OR loser_id = :pid)
            ORDER BY tourney_date ASC
        """)"""
content = content.replace(old_sql, new_sql)

# Return match counts for surfaces
old_return = """        # Surface Computations
        h_w = surfaces["Hard"]["w"]
        h_l = surfaces["Hard"]["l"]"""
new_return = """        # Surface Computations
        h_w = surfaces["Hard"]["w"]
        h_l = surfaces["Hard"]["l"]
        surfaces["Hard"]["matches"] = h_w + h_l
        surfaces["Clay"]["matches"] = surfaces["Clay"]["w"] + surfaces["Clay"]["l"]
        # Grass matches already counted manually"""
content = content.replace(old_return, new_return)

with open(r'e:\Project\Backend\main.py', 'w', encoding='utf-8') as f:
    f.write(content)

## 2. Fix App.jsx (Routing)
with open(r'e:\Project\frontend\src\App.jsx', 'r', encoding='utf-8') as f:
    content2 = f.read()
if '<Route path="/performance/:id"' not in content2:
    content2 = content2.replace(
        '<Route path="/performance" element={<PerformanceAnalysis />} />', 
        '<Route path="/performance" element={<PerformanceAnalysis />} />\n          <Route path="/performance/:id" element={<PerformanceAnalysis />} />'
    )
with open(r'e:\Project\frontend\src\App.jsx', 'w', encoding='utf-8') as f:
    f.write(content2)

print("Backend and routing patched.")
