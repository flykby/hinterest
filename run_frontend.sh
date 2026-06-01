#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/frontend"

if [[ ! -d node_modules ]]; then
  echo "Устанавливаю зависимости React (npm install)..."
  npm install
fi

echo "Hinterest React: http://127.0.0.1:5173/"
exec npm run dev
