#!/usr/bin/env bash

set -e

python create_admin.py

python -u email_worker.py &

exec gunicorn run:app --bind "0.0.0.0:$PORT"