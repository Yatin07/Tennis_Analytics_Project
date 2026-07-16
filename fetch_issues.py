import urllib.request
import json
import traceback

try:
    url = 'https://api.github.com/repos/Tennismylife/TML-Rankings-Database/issues?state=all'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as response:
        issues = json.loads(response.read())
        if not issues:
            print("No issues found.")
        for i in issues:
            print(f"#{i['number']} - {i['title']} ({i['state']})")
            print(f"Body: {i.get('body', 'No body')}\n")
except Exception as e:
    print(f"Error fetching issues: {e}")
    traceback.print_exc()
