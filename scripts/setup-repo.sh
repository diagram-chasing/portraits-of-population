#!/usr/bin/env bash
set -e

# Reads .env and sets GitHub secrets + variables for this repo.
# Usage: bash scripts/setup-repo.sh [owner/repo]
#
# If no repo argument is given, uses the current git remote origin.

REPO=${1:-$(gh repo view --json nameWithOwner -q .nameWithOwner)}

if [ ! -f .env ]; then
  echo "No .env file found. Copy .env.example to .env and fill in values."
  exit 1
fi

echo "Setting up $REPO..."

load_var() {
  grep -E "^$1=" .env | cut -d '=' -f2-
}

# Secrets
for key in NETLIFY_AUTH_TOKEN NETLIFY_SITE_ID; do
  val=$(load_var "$key")
  if [ -n "$val" ]; then
    echo "$val" | gh secret set "$key" --repo "$REPO"
    echo "  secret: $key"
  fi
done

# Variables
for key in ANALYTICS_ID BASE_URL; do
  val=$(load_var "$key")
  if [ -n "$val" ]; then
    gh variable set "$key" --body "$val" --repo "$REPO"
    echo "  var:    $key"
  fi
done

echo "Done."
