import os

files_to_include = [
    ("BACKEND: app.py", "app.py"),
    ("BACKEND: feature_extraction.py", "feature_extraction.py"),
    ("FRONTEND: templates/index.html", "templates/index.html"),
    ("FRONTEND: templates/dashboard.html", "templates/dashboard.html"),
    ("DATABASE: scans_history.json (Sample)", "scans_history.json")
]

output_file = "SOURCE_CODE_FINAL.txt"

with open(output_file, "w", encoding="utf-8") as out:
    out.write("=" * 80 + "\n")
    out.write("PHISHGUARD AI - PROJECT SOURCE CODE REPORT\n")
    out.write("=" * 80 + "\n\n")
    
    for title, filepath in files_to_include:
        out.write(f"\n[SECTION: {title}]\n")
        out.write("-" * 80 + "\n")
        try:
            if os.path.exists(filepath):
                with open(filepath, "r", encoding="utf-8") as f:
                    if filepath.endswith(".json"):
                        # Only take first 50 lines of JSON for database sample
                        lines = f.readlines()[:50]
                        out.writelines(lines)
                        out.write("\n... (truncated for report) ...\n")
                    else:
                        out.write(f.read())
            else:
                out.write(f"File not found: {filepath}\n")
        except Exception as e:
            out.write(f"Error reading file: {e}\n")
        out.write("\n" + "=" * 80 + "\n")

print(f"Successfully consolidated source code into {output_file}")
