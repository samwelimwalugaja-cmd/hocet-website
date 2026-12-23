#!/usr/bin/env bash
# Send HOCET recurring donation reminders (SMS + email).
set -e
cd "$(dirname "$0")/.."
./venv/bin/python manage.py send_recurring_reminders >> logs/recurring_reminders.log 2>&1
