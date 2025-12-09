"""
Assign static image filenames to existing Book records by matching static filenames
in `home/static/images/` to book titles (token or slug matches). Run as:

python scripts\assign_static_images.py

This will set `static_image` on Book when a good match is found.
"""
import os
import sys
import django

# Ensure project root is on sys.path so Django settings can be imported
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Set settings module and initialize Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'onlinebookstore.settings')
django.setup()

from home.models import Book
from django.utils.text import slugify
import re

STATIC_DIR = os.path.join(os.path.dirname(__file__), '..', 'home', 'static', 'images')
STATIC_DIR = os.path.normpath(STATIC_DIR)

if not os.path.isdir(STATIC_DIR):
    print('Static images directory not found:', STATIC_DIR)
    raise SystemExit(1)

files = [f for f in os.listdir(STATIC_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]

count = 0
for b in Book.objects.all():
    if b.static_image:
        continue
    title = (b.title or '').strip().lower()
    if not title:
        continue
    # try exact slug match
    slug_name = slugify(b.title)
    for f in files:
        if f.lower().startswith(slug_name):
            b.static_image = f
            b.save()
            count += 1
            print(f"Assigned by slug: {b.title} -> {f}")
            break
    if b.static_image:
        continue
    # token match
    tokens = re.findall(r"\w+", title)
    for f in files:
        base = os.path.splitext(f)[0].lower()
        for t in tokens:
            if t and (t in base or base in t):
                b.static_image = f
                b.save()
                count += 1
                print(f"Assigned by token: {b.title} -> {f}")
                break
        if b.static_image:
            break

print(f"Done. Assigned images to {count} books.")
