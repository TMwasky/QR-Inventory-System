#!/bin/sh
set -e

echo "Waiting for database..."

until python - << END
import psycopg2, os
try:
    psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        port=os.environ.get("DB_PORT", 5432)
    )
    print("DB ready")
except Exception as e:
    print("DB not ready")
    raise e
END
do
  echo "Retrying DB connection..."
  sleep 3
done

echo "Running migrations..."
flask db upgrade

echo "Seeding database..."
python seed.py

echo "Starting Gunicorn..."
exec gunicorn -w 4 -k gthread -b 0.0.0:5000 run:app