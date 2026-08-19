from langchain_ollama import ChatOllama
from tools import search_code, read_file, run_tests
import re
import os

llm = ChatOllama(
    model="qwen2.5:1.5b",
    temperature=0
)

def run_agent(repo_path, issue):
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", issue.lower())

    search_result = []

    for word in words:
        if len(word) >= 4:
            search_result.extend(search_code(repo_path, word))

    search_result = list(dict.fromkeys(search_result))

    python_files = [
        file for file in search_result
        if file.endswith(".py")
        and not os.path.basename(file).startswith("test_")
    ]

    if not python_files:
        return "No relevant Python files found."

    code_context = []

    for file in python_files[:5]:
        file = os.path.abspath(file)
        code_context.append(
            f"FILE: {file}\n{read_file(file)}"
        )

    combined_code = "\n\n".join(code_context)

    test_before = run_tests(repo_path)

    if "failed" not in test_before.lower() and "error" not in test_before.lower():
        return "No issue found. All tests are passing."

    prompt = f"""
You are a Python debugging agent.

USER ISSUE:
{issue}

SOURCE CODE:
{combined_code}

FAILING TEST:
{test_before}

Find the actual bug in the source code.

Do not modify test files.

Return exactly:

FILE:
<full source file path>

OLD_CODE:
<exact code currently in the source file>

NEW_CODE:
<complete corrected code>

The NEW_CODE must fix the user's issue.
Do not change anything unrelated.
Do not use markdown code fences.
"""

    response = llm.invoke(prompt)
    result = response.content.strip()

    file_match = re.search(
        r"FILE:\s*(.*?)(?=\s*OLD_CODE:)",
        result,
        re.DOTALL
    )

    old_match = re.search(
        r"OLD_CODE:\s*(.*?)(?=\s*NEW_CODE:)",
        result,
        re.DOTALL
    )

    new_match = re.search(
        r"NEW_CODE:\s*(.*)$",
        result,
        re.DOTALL
    )

    if not file_match or not old_match or not new_match:
        return "Agent could not produce a valid fix."

    source_file = file_match.group(1).strip()
    old_code = old_match.group(1).strip()
    new_code = new_match.group(1).strip()

    source_file = source_file.replace("```", "").strip()

    if not os.path.isabs(source_file):
        source_file = os.path.join(repo_path, source_file)

    source_file = os.path.normpath(source_file)

    if os.path.basename(source_file).startswith("test_"):
        return "Agent selected a test file. No changes made."

    old_code = re.sub(r"```python\s*", "", old_code)
    old_code = re.sub(r"```", "", old_code).strip()

    new_code = re.sub(r"```python\s*", "", new_code)
    new_code = re.sub(r"```", "", new_code).strip()

    if not os.path.exists(source_file):
        return "Source file not found."

    current_code = read_file(source_file)

    if old_code not in current_code:
        return "OLD_CODE does not match the actual source file."

    if old_code == new_code:
        return "No change required."

    updated_code = current_code.replace(old_code, new_code, 1)

    with open(source_file, "w", encoding="utf-8") as file:
        file.write(updated_code)

    verification = read_file(source_file)

    if new_code not in verification:
        return "File update failed."

    test_after = run_tests(repo_path)

    if "failed" not in test_after.lower() and "error" not in test_after.lower():
        return (
            f"Updated {source_file}\n\n"
            f"Final test result:\n{test_after}\n\n"
            "Issue fixed successfully."
        )

    return (
        f"Updated {source_file}\n\n"
        f"Final test result:\n{test_after}\n\n"
        "The source was changed, but the tests still fail."
    )