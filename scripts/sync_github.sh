#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

MSG="${1:-chore: cập nhật dữ liệu và chatbot ($(date '+%Y-%m-%d %H:%M:%S'))}"

echo "1. Đang đóng gói lại dữ liệu chatbot (chatbot_kb.json)..."
python3 scripts/build_chatbot_bundle.py

echo "2. Kiểm tra thay đổi Git..."
git add -A

if git diff --cached --quiet; then
  echo "Không có thay đổi mới để commit."
else
  git commit -m "$MSG"
fi

if ! git remote get-url origin >/dev/null 2>&1; then
  echo "CHƯA CÓ REMOTE 'origin'. Hãy chạy: git remote add origin git@github.com:<username>/<ten-repo>.git"
  exit 1
fi

echo "3. Đang đẩy lên GitHub (origin main)..."
git push -u origin main
echo "Hoàn tất! GitHub và GitHub Pages sẽ tự động cập nhật trong 1-2 phút."
