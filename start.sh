#!/usr/bin/env bash

python -u email_worker.py &

exec gunicorn "app:create_app()" --bind "0.0.0.0:$PORT"