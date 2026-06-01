#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

VENV=".venv"
PY="$VENV/bin/python"
PIP="$VENV/bin/pip"

if [[ ! -d "$VENV" ]]; then
  echo "Создаю виртуальное окружение..."
  python3 -m venv "$VENV"
fi

"$PIP" install -q -r requirements.txt

if ! "$PY" -c "import PIL" 2>/dev/null; then
  echo "Устанавливаю Pillow..."
  "$PIP" install -q Pillow
fi

mkdir -p media/pins
"$PY" manage.py migrate --noinput
"$PY" manage.py seed_demo

echo "Hinterest: http://127.0.0.1:8000/"
echo "Админка:   http://127.0.0.1:8000/admin/"
echo "Суперпользователь: $PY manage.py createsuperuser"
exec "$PY" manage.py runserver
