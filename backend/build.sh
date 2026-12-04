cat <<'EOF' >build.sh
#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
EOF
chmod +x build.sh
cd ..
