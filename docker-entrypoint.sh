#!/bin/sh
# Apply database migrations, create the demo accounts if DEMO_PASSWORD is set,
# then start the web server.
set -e
flask --app app db upgrade
if [ -n "$DEMO_PASSWORD" ]; then
  flask --app app seed-demo
fi
exec gunicorn -w 2 --threads 4 --timeout 180 --bind "0.0.0.0:${PORT}" app:app
