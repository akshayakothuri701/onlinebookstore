"""
Populate the Book table from the fallback lists. Run from project root:
python scripts\populate_from_fallbacks.py

This script will create Book records for known fallback entries and set
`static_image` so category pages display covers.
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

CATEGORY_FALLBACKS = {
    'fiction': [
        {'title': 'The Alchemist', 'author': 'Paulo Coelho', 'price': 299, 'image': 'top1.png'},
        {'title': '1984', 'author': 'George Orwell', 'price': 299, 'image': 'fic2.png'},
        {'title': 'The Great Gatsby', 'author': 'F. Scott Fitzgerald', 'price': 259, 'image': 'f3.png'},
    ],
    'nonfiction': [
        {'title': 'Sapiens', 'author': 'Yuval Noah Harari', 'price': 450, 'image': 'nfic1.png'},
        {'title': 'A Brief History of Time', 'author': 'Stephen Hawking', 'price': 399, 'image': 'sc1.png'},
        {'title': 'The Selfish Gene', 'author': 'Richard Dawkins', 'price': 349, 'image': 'sc3.png'},
    ],
    'academics': [
        {'title': 'Calculus', 'author': 'James Stewart', 'price': 599, 'image': 'aca1.png'},
        {'title': 'Physics for Scientists and Engineers', 'author': 'Serway & Jewett', 'price': 699, 'image': 'aca2.png'},
        {'title': 'Organic Chemistry', 'author': 'Paula Bruice', 'price': 799, 'image': 'aca3.png'},
    ],
    'children': [
        {'title': "Charlotte's Web", 'author': 'E.B. White', 'price': 299, 'image': 'chil1.png'},
        {'title': 'Matilda', 'author': 'Roald Dahl', 'price': 349, 'image': 'chil2.png'},
        {'title': 'Charlie and the Chocolate Factory', 'author': 'Roald Dahl', 'price': 299, 'image': 'chil3.png'},
    ],
    'comics': [
        {'title': 'Watchmen', 'author': 'Alan Moore', 'price': 499, 'image': 'comic1.png'},
        {'title': 'Maus', 'author': 'Art Spiegelman', 'price': 399, 'image': 'comic2.png'},
        {'title': 'The Sandman', 'author': 'Neil Gaiman', 'price': 599, 'image': 'comic3.png'},
    ],
    'young_adults': [
        {'title': 'The Hunger Games', 'author': 'Suzanne Collins', 'price': 399, 'image': 'y1.png'},
        {'title': 'Divergent', 'author': 'Veronica Roth', 'price': 349, 'image': 'y2.png'},
        {'title': 'The Fault in Our Stars', 'author': 'John Green', 'price': 299, 'image': 'y3.png'},
    ],
    'languages': [
        {'title': 'English Grammar in Use', 'author': 'Raymond Murphy', 'price': 499, 'image': 'l1.png'},
        {'title': 'Word Power Made Easy', 'author': 'Norman Lewis', 'price': 399, 'image': 'l2.png'},
        {'title': 'Fluent Forever', 'author': 'Gabriel Wyner', 'price': 449, 'image': 'l3.png'},
    ],
    'horror': [
        {'title': 'It', 'author': 'Stephen King', 'price': 499, 'image': 'h1.png'},
        {'title': 'The Shining', 'author': 'Stephen King', 'price': 449, 'image': 'h2.png'},
        {'title': 'Dracula', 'author': 'Bram Stoker', 'price': 399, 'image': 'h3.png'},
    ],
    'romance': [
        {'title': 'Pride and Prejudice', 'author': 'Jane Austen', 'price': 299, 'image': 'r1.png'},
        {'title': 'Me Before You', 'author': 'Jojo Moyes', 'price': 349, 'image': 'r2.png'},
        {'title': 'Outlander', 'author': 'Diana Gabaldon', 'price': 399, 'image': 'r3.png'},
    ],
    'science': [
        {'title': 'A Brief History of Time', 'author': 'Stephen Hawking', 'price': 399, 'image': 'sc1.png'},
        {'title': 'The Selfish Gene', 'author': 'Richard Dawkins', 'price': 349, 'image': 'sc3.png'},
        {'title': 'Cosmos', 'author': 'Carl Sagan', 'price': 399, 'image': 'sc3.png'},
    ],
    'self_help': [
        {'title': 'Atomic Habits', 'author': 'James Clear', 'price': 499, 'image': 's3.png'},
        {'title': 'How to Win Friends and Influence People', 'author': 'Dale Carnegie', 'price': 299, 'image': 's2.png'},
        {'title': 'The 7 Habits of Highly Effective People', 'author': 'Stephen R. Covey', 'price': 399, 'image': 's1.png'},
    ],
    'mystery': [
        {'title': 'Gone Girl', 'author': 'Gillian Flynn', 'price': 399, 'image': 'm1.png'},
        {'title': 'The Girl with the Dragon Tattoo', 'author': 'Stieg Larsson', 'price': 449, 'image': 'm2.png'},
        {'title': 'Big Little Lies', 'author': 'Liane Moriarty', 'price': 399, 'image': 'm3.png'},
    ],
    'adventure': [
        {'title': 'The Hobbit', 'author': 'J.R.R. Tolkien', 'price': 399, 'image': 'ad1.png'},
        {'title': 'Treasure Island', 'author': 'Robert Louis Stevenson', 'price': 349, 'image': 'ad2.png'},
        {'title': 'The Call of the Wild', 'author': 'Jack London', 'price': 299, 'image': 'add3.png'},
    ],
    'poetry': [
        {'title': 'The Sun and Her Flowers', 'author': 'Rupi Kaur', 'price': 299, 'image': 'p1.png'},
        {'title': 'Milk and Honey', 'author': 'Rupi Kaur', 'price': 299, 'image': 'p2.png'},
        {'title': 'The Odyssey', 'author': 'Homer', 'price': 349, 'image': 'p3.png'},
    ],
}


created = 0
for key, items in CATEGORY_FALLBACKS.items():
    # create a readable category label
    category_label = key.replace('_', ' ').title()
    for it in items:
        title = it['title']
        author = it.get('author', 'Unknown')
        price = it.get('price', 0)
        image = it.get('image', '')

        book, created_flag = Book.objects.get_or_create(
            title=title,
            defaults={
                'author': author,
                'price': price,
                'description': '',
                'category': category_label,
                'static_image': image,
            }
        )
        if created_flag:
            created += 1
            print(f"Created: {title} ({category_label})")
        else:
            # update static_image and category if missing
            changed = False
            if not book.static_image and image:
                book.static_image = image
                changed = True
            if not book.category:
                book.category = category_label
                changed = True
            if changed:
                book.save()
                print(f"Updated: {title}")

print(f"Done — created {created} new books.")
