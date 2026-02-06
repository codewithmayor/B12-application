# B12 Application Submission

Submit your application via GitHub Actions.

## Run it

1. Actions → Submit Application → Run workflow
2. Enter your name, email, and resume link
3. Copy the receipt from the output

The script auto-detects your repo and run links from GitHub environment variables.

## Run locally

```bash
export B12_NAME="Your Name"
export B12_EMAIL="you@example.com"
export B12_RESUME_LINK="https://resume.example.com"
export B12_REPOSITORY_LINK="https://github.com/your/repo"
export B12_ACTION_RUN_LINK="https://github.com/your/repo/actions/runs/123456"
python3 submit_application.py
```

Or pass args:

```bash
python3 submit_application.py "Your Name" "you@example.com" "https://resume.example.com"
```

Requires Python 3.x. No dependencies.
