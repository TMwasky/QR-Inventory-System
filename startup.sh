#!/bin/sh
set -e

#Exit immediately if FLASK_ENV is not set
: "${FLASK_ENV:?FLASK_ENV is not set. Please set it to test/dev/prod.}"
echo "Environment: $FLASK_ENV"

# Only skip DB connection wait in test
if [ "$FLASK_ENV" != "test" ]; then
  #Fail fast if any DB variable is missing
  : "${DB_HOST:?DB_HOST is not set}"
  : "${DB_NAME:?DB_NAME is not set}"
  : "${DB_USER:?DB_USER is not set}"
  : "${DB_PASSWORD:?DB_PASSWORD is not set}"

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
else
  echo "Test environment - skipping Postgress DB wait"]
  rm -rfv ./app.db
  rm -rfv ./app/app.db
  rm -rfv ./instance/app.db
  rm -rfv ./migrations/*
  # 1. Initialize the migrations folder
  flask db init
  # 2. Create the migration script based on your models
  flask db migrate -m "create user and device tables"
fi

# Always run migrations and seed
echo "Running migrations..."
flask db upgrade

echo "Seeding database..."
python seed.py

echo "Starting Gunicorn..."
exec gunicorn -w 4 -k gthread -b 0.0.0.0:5000 run:app