# Create Pull Request

Create a PR from dev to main branch.

## Usage

```
/create-pr
```

## Instructions

1. **Ensure you're on dev branch with latest changes:**
   ```bash
   git checkout dev
   git status  # Check for uncommitted changes
   ```

2. **Run tests:**
   ```bash
   pytest tests/ -v
   ```
   All tests must pass before creating PR.

3. **Push dev branch:**
   ```bash
   git push origin dev
   ```

4. **Create PR using GitHub CLI:**
   ```bash
   gh pr create --base main --head dev --title "Merge dev to main" --body "## Summary
   - [List changes here]

   ## Test Results
   All tests passing locally.

   ## Checklist
   - [ ] Tests pass
   - [ ] No breaking changes
   - [ ] Ready for HF deployment"
   ```

5. **Wait for CI:**
   - GitHub Actions will run tests on the PR
   - Review any failures before merging

## Alternative: GitHub Web UI

1. Go to https://github.com/Liis-com/simulator
2. Click "Pull requests" → "New pull request"
3. Set base: `main`, compare: `dev`
4. Add title and description
5. Create PR

## After Merge

The main branch is updated. To deploy to HF Space, use `/deploy-hf`.
