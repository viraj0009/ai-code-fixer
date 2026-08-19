# AI Code Fixer

An AI-powered Python debugging agent that analyzes a software repository, identifies bugs, modifies the relevant source code, and runs tests to verify the fix.

## Features

- Accepts any Python project path
- Accepts a natural-language bug description
- Searches the repository for relevant Python files
- Reads the relevant source code
- Runs existing tests
- Uses Qwen 2.5 to analyze the bug
- Generates a proposed code fix
- Prevents modification of test files
- Updates the source file
- Runs tests after the fix
- Reports whether the fix passed the tests
- Provides a Streamlit web interface

## Project Structure

```text
Company Assisgnment/
│
├── agent.py
├── app.py
├── tools.py
├── requirements.txt
├── README.md
│
└── agent_test_repo/
    ├── auth.py
    └── test_auth.py