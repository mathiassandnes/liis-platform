# Deploy to HF Space

Deploy the simulator to Hugging Face Space.

## Usage

```
/deploy-hf
```

## Instructions

1. **Ensure you're on main branch:**
   ```bash
   git checkout main
   ```

2. **Verify all tests pass:**
   ```bash
   pytest tests/ -v
   ```

3. **Push to HF Space:**
   ```bash
   git push hf main --force
   ```

   If `hf` remote not configured:
   ```bash
   git remote add hf https://huggingface.co/spaces/Liisdotcom/simulator
   ```

## Prerequisites

- Must be on `main` branch (not `dev`)
- All tests must pass
- HF remote must be configured with write access

## Via GitHub Actions (Recommended)

1. Go to GitHub repo → Actions → "Deploy to HF Space"
2. Click "Run workflow"
3. Type "deploy" to confirm
4. Wait for deployment to complete

This method:
- Runs tests before deploying
- Uses stored HF_TOKEN secret
- Creates deployment summary

## After Deployment

Verify at: https://huggingface.co/spaces/Liisdotcom/simulator

The Space will rebuild automatically (1-2 minutes).
