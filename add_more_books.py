import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'onlinebookstore.settings')
django.setup()

from home.models import Book

more_books = [
    # Horror
    {
        'title': 'It',
        'author': 'Stephen King',
        'price': 499.00,
        'description': 'A terrifying tale of an evil clown preying on children in Derry.',
        'category': 'Horror'
    },
    {
        'title': 'The Shining',
        'author': 'Stephen King',
        'price': 449.00,
        'description': 'A family becomes winter caretakers at an isolated hotel with a dark past.',
        'category': 'Horror'
    },
    {
        'title': 'Dracula',
        'author': 'Bram Stoker',
        'price': 399.00,
        'description': 'The classic gothic vampire novel.',
        'category': 'Horror'
    },
    # Poetry
    {
        'title': 'Milk and Honey',
        'author': 'Rupi Kaur',
        'price': 299.00,
        'description': 'A collection of poetry and prose about survival, love, loss and femininity.',
        'category': 'Poetry'
    },
    {
        'title': 'The Sun and Her Flowers',
        'author': 'Rupi Kaur',
        'price': 299.00,
        'description': 'A poetic exploration of growth and healing.',
        'category': 'Poetry'
    },
    # Comics / Graphic Novels
    {
        'title': 'Watchmen',
        'author': 'Alan Moore',
        'price': 499.00,
        'description': 'A seminal graphic novel that deconstructs superhero myths.',
        'category': 'Comics'
    },
    {
        'title': 'Maus',
        'author': 'Art Spiegelman',
        'price': 399.00,
        'description': 'A Pulitzer Prize-winning graphic novel about the Holocaust.',
        'category': 'Comics'
    },
    {
        'title': 'The Sandman',
        'author': 'Neil Gaiman',
        'price': 599.00,
        'description': 'A fantasy graphic novel series blending myth and modern storytelling.',
        'category': 'Comics'
    },
    # Languages / Educational
    {
        'title': 'English Grammar in Use',
        'author': 'Raymond Murphy',
        'price': 499.00,
        'description': 'A practical reference and practice book for intermediate learners of English.',
        'category': 'Languages'
    },
    # Adventure
    {
        'title': 'Treasure Island',
        'author': 'Robert Louis Stevenson',
        'price': 349.00,
        'description': 'A classic adventure tale of pirates and buried gold.',
        'category': 'Adventure'
    }
]

for b in more_books:
    book, created = Book.objects.get_or_create(
        title=b['title'],
        defaults={
            'author': b['author'],
            'price': b['price'],
            'description': b['description'],
            'category': b['category']
        }
    )
    if created:
        print(f"Added: {book.title} ({book.category})")
    else:
        print(f"Exists: {book.title} ({book.category})")

print('Done')
