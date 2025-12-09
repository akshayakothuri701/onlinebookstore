import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','onlinebookstore.settings')
import django
django.setup()
from home.models import Book

children_books = [
    {'title': "Charlotte's Web", 'author': 'E.B. White', 'price': 299.00, 'description':'A story of friendship between a pig and a spider.', 'category':'Children'},
    {'title': 'Matilda', 'author':'Roald Dahl', 'price':349.00, 'description':'A brilliant girl with telekinetic powers.', 'category':'Children'},
    {'title':'Charlie and the Chocolate Factory','author':'Roald Dahl','price':299.00,'description':'A magical chocolate factory adventure.','category':'Children'},
    {'title':'Where the Wild Things Are','author':'Maurice Sendak','price':199.00,'description':'A classic picture book about imaginations.','category':'Children'},
]

for b in children_books:
    book, created = Book.objects.get_or_create(title=b['title'], defaults={'author':b['author'],'price':b['price'],'description':b['description'],'category':b['category']})
    if created:
        print('Added', book.title)
    else:
        print('Exists', book.title)
print('Done')
