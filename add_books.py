import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'onlinebookstore.settings')
django.setup()

from home.models import Book

# Sample books data
books_data = [
    {
        'title': 'The Alchemist',
        'author': 'Paulo Coelho',
        'price': 299.00,
        'description': 'A philosophical novel about personal legend and self-discovery.',
        'category': 'Fiction'
    },
    {
        'title': 'Atomic Habits',
        'author': 'James Clear',
        'price': 499.00,
        'description': 'Practical strategies for building good habits and breaking bad ones.',
        'category': 'Self-Help'
    },
    {
        'title': 'Sapiens',
        'author': 'Yuval Noah Harari',
        'price': 450.00,
        'description': 'A brief history of humankind from the Stone Age to modern times.',
        'category': 'Non-Fiction'
    },
    {
        'title': 'Harry Potter and the Philosopher\'s Stone',
        'author': 'J.K. Rowling',
        'price': 399.00,
        'description': 'A young wizard discovers his magical heritage and attends a magical school.',
        'category': 'Fantasy'
    },
    {
        'title': 'The Hobbit',
        'author': 'J.R.R. Tolkien',
        'price': 349.00,
        'description': 'An adventure about a hobbit who joins a quest to recover treasure.',
        'category': 'Fantasy'
    },
    {
        'title': '1984',
        'author': 'George Orwell',
        'price': 299.00,
        'description': 'A dystopian novel about totalitarianism and surveillance.',
        'category': 'Fiction'
    },
    {
        'title': 'The Great Gatsby',
        'author': 'F. Scott Fitzgerald',
        'price': 259.00,
        'description': 'A classic tale of love, wealth, and the American Dream.',
        'category': 'Fiction'
    },
    {
        'title': 'To Kill a Mockingbird',
        'author': 'Harper Lee',
        'price': 299.00,
        'description': 'A gripping tale of racial injustice and moral growth in the American South.',
        'category': 'Fiction'
    },
    {
        'title': 'The Silent Patient',
        'author': 'Alex Michaelides',
        'price': 499.00,
        'description': 'A psychological thriller about a woman who stops speaking after a crime.',
        'category': 'Thriller'
    },
    {
        'title': 'It Ends with Us',
        'author': 'Colleen Hoover',
        'price': 280.00,
        'description': 'A contemporary romance about family, love, and difficult choices.',
        'category': 'Romance'
    },
    {
        'title': 'The Book Thief',
        'author': 'Markus Zusak',
        'price': 399.00,
        'description': 'A moving story set in Nazi Germany about a girl who steals books.',
        'category': 'Historical Fiction'
    },
    {
        'title': 'Educated',
        'author': 'Tara Westover',
        'price': 399.00,
        'description': 'A memoir about a woman who leaves her survivalist family to pursue education.',
        'category': 'Memoir'
    },
    {
        'title': 'The Subtle Art of Not Giving a F*ck',
        'author': 'Mark Manson',
        'price': 350.00,
        'description': 'A counterintuitive approach to living a good life.',
        'category': 'Self-Help'
    },
    {
        'title': 'How to Win Friends and Influence People',
        'author': 'Dale Carnegie',
        'price': 299.00,
        'description': 'Classic techniques for building relationships and communication.',
        'category': 'Self-Help'
    },
    {
        'title': 'Ikigai',
        'author': 'Héctor García',
        'price': 250.00,
        'description': 'A book exploring the Japanese concept of ikigai - the reason for being.',
        'category': 'Self-Help'
    },
    {
        'title': 'The Psychology of Money',
        'author': 'Morgan Housel',
        'price': 399.00,
        'description': 'Stories about money, investing, and the psychology behind financial decisions.',
        'category': 'Finance'
    },
    {
        'title': 'Pride and Prejudice',
        'author': 'Jane Austen',
        'price': 299.00,
        'description': 'A romantic novel about Elizabeth Bennet and Mr. Darcy.',
        'category': 'Romance'
    },
    {
        'title': 'Gone Girl',
        'author': 'Gillian Flynn',
        'price': 399.00,
        'description': 'A gripping psychological thriller about a missing wife.',
        'category': 'Thriller'
    },
    {
        'title': 'A Brief History of Time',
        'author': 'Stephen Hawking',
        'price': 399.00,
        'description': 'An exploration of time, black holes, and the nature of the universe.',
        'category': 'Science'
    },
    {
        'title': 'The Selfish Gene',
        'author': 'Richard Dawkins',
        'price': 349.00,
        'description': 'A revolutionary look at evolution from the gene\'s perspective.',
        'category': 'Science'
    }
]

# Add books to database
for book_data in books_data:
    book, created = Book.objects.get_or_create(
        title=book_data['title'],
        defaults={
            'author': book_data['author'],
            'price': book_data['price'],
            'description': book_data['description'],
            'category': book_data['category']
        }
    )
    if created:
        print(f"✓ Added: {book.title}")
    else:
        print(f"- Already exists: {book.title}")

print("\n✅ All books added successfully!")
