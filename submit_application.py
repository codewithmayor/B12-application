#!/usr/bin/env python3

import json
import os
import sys
import hmac
import hashlib
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def get_timestamp():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')


def create_payload(name, email, resume_link, repository_link, action_run_link):
    payload = {
        "action_run_link": action_run_link,
        "email": email,
        "name": name,
        "repository_link": repository_link,
        "resume_link": resume_link,
        "timestamp": get_timestamp()
    }
    return json.dumps(payload, separators=(',', ':'), ensure_ascii=False, sort_keys=True)


def calculate_signature(json_body, secret):
    body_bytes = json_body.encode('utf-8')
    secret_bytes = secret.encode('utf-8')
    signature = hmac.new(secret_bytes, body_bytes, hashlib.sha256).hexdigest()
    return f"sha256={signature}"


def submit_application(name, email, resume_link, repository_link, action_run_link, signing_secret):
    json_body = create_payload(name, email, resume_link, repository_link, action_run_link)
    signature = calculate_signature(json_body, signing_secret)
    
    url = "https://b12.io/apply/submission"
    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": signature
    }
    
    try:
        req = Request(url, data=json_body.encode('utf-8'), headers=headers, method='POST')
        with urlopen(req) as response:
            response_body = response.read().decode('utf-8')
            result = json.loads(response_body)
            
            if result.get('success'):
                receipt = result.get('receipt', '')
                print(receipt)
                return receipt
            else:
                print(f"Submission failed: {response_body}", file=sys.stderr)
                sys.exit(1)
                
    except HTTPError as e:
        error_body = e.read().decode('utf-8') if e.fp else str(e)
        print(f"HTTP Error {e.code}: {error_body}", file=sys.stderr)
        sys.exit(1)
    except URLError as e:
        print(f"URL Error: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"JSON decode error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


def get_github_action_run_link():
    github_server = os.environ.get('GITHUB_SERVER_URL', 'https://github.com')
    github_repo = os.environ.get('GITHUB_REPOSITORY', '')
    github_run_id = os.environ.get('GITHUB_RUN_ID', '')
    
    if github_repo and github_run_id:
        return f"{github_server}/{github_repo}/actions/runs/{github_run_id}"
    return None


def get_github_repository_link():
    github_server = os.environ.get('GITHUB_SERVER_URL', 'https://github.com')
    github_repo = os.environ.get('GITHUB_REPOSITORY', '')
    
    if github_repo:
        return f"{github_server}/{github_repo}"
    return None


def main():
    signing_secret = os.environ.get('B12_SIGNING_SECRET', 'hello-there-from-b12')
    
    name = os.environ.get('B12_NAME') or (sys.argv[1] if len(sys.argv) > 1 else None)
    email = os.environ.get('B12_EMAIL') or (sys.argv[2] if len(sys.argv) > 2 else None)
    resume_link = os.environ.get('B12_RESUME_LINK') or (sys.argv[3] if len(sys.argv) > 3 else None)
    repository_link = os.environ.get('B12_REPOSITORY_LINK') or get_github_repository_link()
    action_run_link = os.environ.get('B12_ACTION_RUN_LINK') or get_github_action_run_link()
    
    if not name:
        print("Error: name is required. Set B12_NAME environment variable or pass as first argument.", file=sys.stderr)
        sys.exit(1)
    if not email:
        print("Error: email is required. Set B12_EMAIL environment variable or pass as second argument.", file=sys.stderr)
        sys.exit(1)
    if not resume_link:
        print("Error: resume_link is required. Set B12_RESUME_LINK environment variable or pass as third argument.", file=sys.stderr)
        sys.exit(1)
    if not repository_link:
        print("Error: repository_link is required. Set B12_REPOSITORY_LINK environment variable.", file=sys.stderr)
        sys.exit(1)
    if not action_run_link:
        print("Error: action_run_link is required. Set B12_ACTION_RUN_LINK environment variable.", file=sys.stderr)
        sys.exit(1)
    
    receipt = submit_application(name, email, resume_link, repository_link, action_run_link, signing_secret)
    sys.exit(0)


if __name__ == '__main__':
    main()
