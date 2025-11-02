#!/bin/sh
set -e  # Exit immediately if a command fails

echo "========================================="
echo "Starting MeowMart Django container..."
echo "========================================="

# Apply database migrations
echo "Applying database migrations..."
python manage.py makemigrations --noinput
python manage.py migrate --noinput

# Seed initial store data if not already done
echo "Checking if database needs seeding..."
if python manage.py shell -c "from store.models import Product; import sys; sys.exit(0 if Product.objects.exists() else 1)"; then
  echo "Data already seeded — skipping seed_store."
else
  echo "Seeding initial store data..."
  python manage.py seed_store || echo "Warning: seed_store command failed or not found."
fi

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Start Gunicorn
echo "Starting Gunicorn..."
exec gunicorn storefront.wsgi:application --bind 0.0.0.0:9000 --workers 4 --log-level debug
