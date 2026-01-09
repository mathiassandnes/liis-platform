# Run Tests

Run the test suite to verify changes before committing.

## Usage

```
/run-tests
```

## Instructions

1. **Run the full test suite:**
   ```bash
   cd /Users/mathi/CursorProjects/Liis.com\ -\ Simulator/simulator
   pytest tests/ -v
   ```

2. **If tests fail:**
   - Review the error output
   - Fix the failing tests or the code they're testing
   - Re-run until all tests pass

3. **Run specific test files:**
   ```bash
   pytest tests/test_config.py -v      # Config validation
   pytest tests/test_calculations.py -v # Core math
   pytest tests/test_app.py -v          # App smoke tests
   ```

4. **Run with coverage (optional):**
   ```bash
   pip install pytest-cov
   pytest tests/ -v --cov=. --cov-report=term-missing
   ```

## Test Categories

| File | Tests |
|------|-------|
| `test_config.py` | Config structure, required fields, value ranges |
| `test_calculations.py` | EoLRR, circular vs linear profit, fleet economics |
| `test_app.py` | Imports, config loading, product details |

## Before Committing

All tests must pass before:
- Committing to dev branch
- Creating a PR to main
- Deploying to HF Space
