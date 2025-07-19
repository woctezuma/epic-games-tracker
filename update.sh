commit_if_changed() {
    git diff --cached --quiet || git commit -m "$1"
}

python prepare_webhooks.py

python fetch_mappings_for_today.py

git add data/page_mappings.json
commit_if_changed "💼 Update page mappings"

git push
