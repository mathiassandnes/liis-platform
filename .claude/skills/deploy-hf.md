# Deploy to HF Space

Deploy the simulator to Hugging Face Space.

## Usage

```
/deploy-hf [commit message]
```

## Instructions

This skill automatically commits and deploys changes to Hugging Face Spaces.

1. **Stage and commit changes:**
   - Stage modified files (app.py, strategy_v2.py, etc.)
   - Generate commit message from changes if not provided
   - Commit with Co-Authored-By tag

2. **Push to HF Space:**
   ```bash
   git push hf main
   ```

3. **Confirm deployment:**
   - Output the HF Spaces URL
   - Note that rebuild takes 1-2 minutes

## Auto-Deploy Workflow

When iterating on this project, ALWAYS deploy after making changes:

```bash
# 1. Add changed files
git add app.py strategy_v2.py  # or specific files changed

# 2. Commit with descriptive message
git commit -m "Description of changes

Co-Authored-By: Claude Opus 4.5 <noreply@anthropic.com>"

# 3. Push to HF
git push hf main
```

## Prerequisites

- HF remote configured: `git remote add hf https://huggingface.co/spaces/Liisdotcom/simulator`
- Write access to the Space

## After Deployment

Live at: https://huggingface.co/spaces/Liisdotcom/simulator

The Space rebuilds automatically (1-2 minutes).
