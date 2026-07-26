import os

key = "c79663b734mshe3f16cd56b18098p1f8467jsna4c85b39d02e"
replacement = "see .env"
replacement_code = "os.environ.get('RAPIDAPI_KEY')"

files_to_clean_md = [
    r"e:\Project\scripts\data_import\PIPELINE_AUDIT.md",
]

files_to_clean_py = [
    r"e:\Project\fetch_rapidapi_rankings.py",
    r"e:\Project\scripts\data_import\fetch_rapidapi_rankings.py",
]

# Clean MD files
for fpath in files_to_clean_md:
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()
        content = content.replace(key, replacement)
        with open(fpath, "w", encoding="utf-8") as f:
            f.write(content)

# Clean PY files (also need to add import os, from dotenv import load_dotenv)
for fpath in files_to_clean_py:
    if os.path.exists(fpath):
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()
        
        if key in content:
            content = content.replace(f'"{key}"', replacement_code)
            content = "import os\nfrom dotenv import load_dotenv\nload_dotenv()\n\n" + content
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(content)

# Update .gitignore
gitignore_path = r"e:\Project\.gitignore"
with open(gitignore_path, "a", encoding="utf-8") as f:
    f.write("\n.env\n")

# Create .env
env_path = r"e:\Project\.env"
with open(env_path, "w", encoding="utf-8") as f:
    f.write(f"RAPIDAPI_KEY={key}\n")
    
print("Cleanup complete.")
