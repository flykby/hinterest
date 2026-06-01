#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [[ ! -d .venv ]]; then
  echo "Создаю виртуальное окружение..."
  python3 -m venv .venv
fi

source .venv/bin/activate
pip install -q -r requirements.txt

mkdir -p media/pins
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py setup_permissions

echo "Hinterest: http://127.0.0.1:8000/"
exec python manage.py runserver
