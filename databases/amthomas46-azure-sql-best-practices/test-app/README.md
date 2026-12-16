# Azure SQL Best Practices - Test Application

This directory contains a sample application with **intentionally problematic code** that violates Azure SQL best practices. Use this to test the skill's ability to identify and fix issues.

## Structure

```
test-app/
├── sql/                     # T-SQL scripts with violations
│   ├── procedures/          # Stored procedures with issues
│   ├── queries/             # Ad-hoc queries with problems
│   └── schema/              # Schema with design issues
├── python/                  # Python app with bad patterns
├── node/                    # Node.js app with bad patterns
├── csharp/                  # C# app with bad patterns
└── tests/                   # Test runner and validation
```

## Test Cases

Each file is labeled with the violations it contains:
- 🔴 CRITICAL violations
- 🟡 HIGH violations  
- 🔵 MEDIUM violations

## Usage

1. Ask your AI agent to analyze files in this directory
2. The agent should identify the violations
3. Ask the agent to fix the issues
4. Run the test runner to validate fixes

## Expected Fixes

See `tests/expected-fixes.md` for the expected corrections.
