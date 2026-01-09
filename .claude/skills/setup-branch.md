# Setup Branch

Create and configure the dev branch for development.

## Usage

```
/setup-branch
```

## Instructions

### Initial Setup (One Time)

1. **Create dev branch from main:**
   ```bash
   git checkout main
   git pull origin main
   git checkout -b dev
   git push -u origin dev
   ```

2. **Verify branch exists:**
   ```bash
   git branch -a
   ```

### Daily Workflow

1. **Start work on dev:**
   ```bash
   git checkout dev
   git pull origin dev  # Get latest changes
   ```

2. **Make changes and commit:**
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

3. **Push to dev:**
   ```bash
   git push origin dev
   ```

4. **When ready for release:**
   - Use `/create-pr` to merge dev → main
   - After merge, use `/deploy-hf` to deploy

### Branch Strategy

```
main    ──────●────────●────────●──────  (stable, deployable)
              ↑        ↑        ↑
dev     ●──●──●──●──●──●──●──●──●──●──  (development)
```

- **dev**: All development happens here
- **main**: Stable releases only (via PR)
- **HF Space**: Manual deploy from main only

### Syncing Branches

If main has changes not in dev:
```bash
git checkout dev
git merge main
git push origin dev
```
