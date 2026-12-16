web: flask --app wsgi:app init-db && flask --app wsgi:app bootstrap-admin && gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
