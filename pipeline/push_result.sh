#!/bin/bash
# Actions 전용: 완성 페이지를 써서 커밋·push ($EP)
set -e
(cd pipeline && python3 result_page.py "$EP")
git config user.name "map-of-war-bot" && git config user.email "actions@users.noreply.github.com"
git add -A results RESULT.md 2>/dev/null || true
git commit -qm "완성 페이지: $EP" || { echo "변경 없음"; exit 0; }
for i in 1 2 3 4 5; do
  git pull --rebase --autostash -X theirs -q && git push -q && exit 0
  sleep $((RANDOM % 20 + 10))
done
exit 1
