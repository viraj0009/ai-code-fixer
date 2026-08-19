from pathlib import Path
import subprocess
import sys

def search_code(repo_path, query):
    repo = Path(repo_path)
    results = []

    for file in repo.rglob("*"):
        if file.is_file():
            try:
                content = file.read_text(encoding="utf-8")

                if query.lower() in content.lower():
                    results.append(str(file))
            except(UnicodeDecodeError, PermissionError):
                continue

    return results

def read_file(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()

def edit_file(file_path, old_code, new_code):
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    if old_code not in content:
        return "Old code not found in the file"

    updated_content = content.replace(old_code, new_code, 1)

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(updated_content)

    with open(file_path, "r", encoding="utf-8") as file:
        saved_content = file.read()

    if new_code not in saved_content:
        return "Edit failed: new code was not saved"

    return f"Updated {file_path}"

def run_tests(repo_path):
    import subprocess
    import sys

    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )

    return result.stdout + result.stderr