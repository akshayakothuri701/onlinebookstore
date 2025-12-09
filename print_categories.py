import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','onlinebookstore.settings')
import django
django.setup()
from home.models import Book

cats = list(Book.objects.values_list('category', flat=True).distinct())
print('Distinct categories:')
for c in cats:
    print('-', repr(c))

q='fiction'
books = Book.objects.filter(category__icontains=q)
print('\nBooks with category__icontains("fiction"):', books.count())
for b in books:
    print(' *', b.title, '->', b.category)

# Also test title/description match for 'fiction'
books2 = Book.objects.filter(title__icontains=q) | Book.objects.filter(description__icontains=q)
books2 = books2.distinct()
print('\nBooks with title/description containing "fiction":', books2.count())
for b in books2:
    print(' *', b.title)