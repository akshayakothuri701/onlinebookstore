from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Book, Cart, Order
# -------------------- HOME --------------------
def home(request):
    return render(request, 'index.html')


# -------------------- CATEGORIES --------------------
def categories(request):
    return render(request, 'categories.html')

def cat_fiction(request):
    return category_type(request, 'fiction')

def cat_nonfiction(request):
    return category_type(request, 'nonfiction')

def cat_academics(request):
    return category_type(request, 'academics')

def cat_children(request):
    return category_type(request, 'children')

def cat_comics(request):
    return category_type(request, 'comics')

def cat_young_adults(request):
    return category_type(request, 'young_adults')

def cat_languages(request):
    return category_type(request, 'languages')

def cat_horror(request):
    return category_type(request, 'horror')

def cat_romance(request):
    return category_type(request, 'romance')

def cat_science(request):
    return category_type(request, 'science')

def cat_self_help(request):
    return category_type(request, 'self_help')

def cat_mystery(request):
    return category_type(request, 'mystery')

def cat_adventure(request):
    return category_type(request, 'adventure')

def cat_poetry(request):
    return category_type(request, 'poetry')


# -------------------- BEST SELLERS --------------------
def best_sellers(request):
    return render(request, 'best_sellers.html')

def bs_top10(request):
    return render(request, 'best_sellers/top10.html')

def bs_most_reviewed(request):
    return render(request, 'best_sellers/most_reviewed.html')

def bs_editors_choice(request):
    def ai_recommend(request):
        """Return recommendations as a list of dicts. This implementation:
        - searches title/author/description/category
        - falls back to tokenized search and topic->category mapping
        - resolves an appropriate static image by scanning `home/static/images/`
          and matching filenames to the book title (or using an explicit map)
        """
        from django.utils.text import slugify
        from django.db.models import Q
        import os
        import re

        query = request.GET.get("q", "").strip()
        recommendations = []

        if query:
            # broad initial query
            q = query.strip()
            base_qs = Book.objects.filter(
                Q(title__icontains=q) | Q(author__icontains=q) | Q(description__icontains=q) | Q(category__icontains=q)
            ).distinct()

            # fallback logic when initial search returns no results
            if not base_qs.exists():
                qq = q.lower()

                # helpful topic -> category mapping
                topic_map = {
                    'kids': ['Children'],
                    'children': ['Children'],
                    'child': ['Children'],
                    'young': ['Young Adults'],
                    'young adults': ['Young Adults'],
                    'ya': ['Young Adults'],
                    'selfhelp': ['Self-Help'],
                    'self-help': ['Self-Help'],
                    'self help': ['Self-Help'],
                    'science': ['Science', 'Non-Fiction'],
                    'nonfiction': ['Non-Fiction'],
                    'non-fiction': ['Non-Fiction'],
                    'fiction': ['Fiction'],
                    'romance': ['Romance'],
                    'thriller': ['Thriller'],
                    'fantasy': ['Fantasy'],
                    'history': ['Historical Fiction', 'Non-Fiction'],
                }

                mapped_cats = topic_map.get(qq, [])

                # token-based search
                tokens = re.findall(r"\w+", qq)
                token_qs = Book.objects.none()
                for t in tokens:
                    token_qs = token_qs | Book.objects.filter(title__icontains=t)
                    token_qs = token_qs | Book.objects.filter(description__icontains=t)
                    token_qs = token_qs | Book.objects.filter(author__icontains=t)
                    token_qs = token_qs | Book.objects.filter(category__icontains=t)

                mapped_qs = Book.objects.none()
                if mapped_cats:
                    mapped_qs = Book.objects.filter(category__in=mapped_cats)

                combined = (token_qs | mapped_qs).distinct()

                # last attempt: search category contains the full query
                if not combined.exists():
                    combined = Book.objects.filter(category__icontains=qq)

                base_qs = combined

            qs = base_qs.distinct()[:40]

            # prepare static images list from home/static/images
            static_images_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')
            static_files = []
            if os.path.isdir(static_images_dir):
                for fname in os.listdir(static_images_dir):
                    if fname.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                        static_files.append(fname)

            # explicit mapping for known titles -> image files
            explicit_map = {
                'the alchemist': 'top1.png',
                'atomic habits': 's3.png',
                'sapiens': 'nfic1.png',
                "harry potter and the philosopher's stone": 'top2.png',
                'the hobbit': 'ad1.png',
                '1984': 'fic2.png',
                'the great gatsby': 'f3.png',
                'to kill a mockingbird': 'f1.png',
                'the silent patient': 'bs2.png',
                'it ends with us': 'r2.png',
                'the book thief': 'bs3.png',
                'educated': 'nfic2.png',
                'the subtle art of not giving a f*ck': 's1.png',
                'how to win friends and influence people': 's2.png',
                'ikigai': 'p1.png',
                'the psychology of money': 'sc2.png',
                'pride and prejudice': 'r1.png',
                'gone girl': 'm1.png',
                'a brief history of time': 'sc1.png',
                'the selfish gene': 'sc3.png',
                "charlotte's web": 'chil1.png',
                'matilda': 'chil2.png',
                'charlie and the chocolate factory': 'chil3.png',
                'where the wild things are': 'chil1.png',
            }

            def resolve_image_for_book(b):
                # 0) prefer explicit static_image filename stored on the model
                if getattr(b, 'static_image', None):
                    si = b.static_image.strip()
                    if si:
                        # allow either filename or full /static/images/ path
                        if si.startswith('/static/'):
                            return si
                        return f"/static/images/{si}"

                # 1) prefer uploaded image
                if getattr(b, 'img') and getattr(b.img, 'url', None):
                    return b.img.url

                title_norm = b.title.strip().lower() if b.title else ''

                # 2) explicit map
                if title_norm in explicit_map and explicit_map[title_norm] in static_files:
                    return f"/static/images/{explicit_map[title_norm]}"

                # 3) try to match any static filename that contains a token from title
                title_tokens = re.findall(r"\w+", title_norm)
                for sf in static_files:
                    sf_base = os.path.splitext(sf)[0].lower()
                    for tk in title_tokens:
                        if tk and (tk in sf_base or sf_base in tk):
                            return f"/static/images/{sf}"

                # 4) try slugified full title match
                slug_name = slugify(b.title) if b.title else ''
                for sf in static_files:
                    if sf.lower().startswith(slug_name):
                        return f"/static/images/{sf}"

                # 5) fallback to a generic image if present
                for fallback in ['bs1.png', 'top1.png', 'f1.png']:
                    if fallback in static_files:
                        return f"/static/images/{fallback}"

                return ''

            for b in qs:
                img_url = resolve_image_for_book(b)
                recommendations.append({
                    'title': b.title,
                    'author': b.author,
                    'price': b.price,
                    'image_url': img_url,
                    'id': b.id,
                })
# Academics
def academics(request):
    books = [
        {'name': 'Calculus', 'author': 'James Stewart', 'image': 'aca1.png', 'price': 599},
        {'name': 'Physics for Scientists and Engineers', 'author': 'Serway & Jewett', 'image': 'aca2.png', 'price': 699},
        {'name': 'Organic Chemistry', 'author': 'Paula Bruice', 'image': 'aca3.png', 'price': 799},
    ]
    return render(request, 'academics.html', {'books': books})

# Children
def children(request):
    books = [
        {'name': "Charlotte's Web", 'author': 'E.B. White', 'image': 'chil1.png', 'price': 299},
        {'name': 'Matilda', 'author': 'Roald Dahl', 'image': 'chil2.png', 'price': 349},
        {'name': 'Charlie and the Chocolate Factory', 'author': 'Roald Dahl', 'image': 'chil3.png', 'price': 299},
    ]
    return render(request, 'children.html', {'books': books})

# Comics
def comics(request):
    books = [
        {'name': 'Watchmen', 'author': 'Alan Moore', 'image': 'comic1.png', 'price': 499},
        {'name': 'Maus', 'author': 'Art Spiegelman', 'image': 'comic2.png', 'price': 399},
        {'name': 'The Sandman', 'author': 'Neil Gaiman', 'image': 'comic3.png', 'price': 599},
    ]
    return render(request, 'comics.html', {'books': books})

# Young Adults
def young_adults(request):
    books = [
        {'name': 'The Hunger Games', 'author': 'Suzanne Collins', 'image': 'y1.png', 'price': 399},
        {'name': 'Divergent', 'author': 'Veronica Roth', 'image': 'y2.png', 'price': 349},
        {'name': 'The Fault in Our Stars', 'author': 'John Green', 'image': 'y3.png', 'price': 299},
    ]
    return render(request, 'young_adults.html', {'books': books})

# Languages
def languages(request):
    books = [
        {'name': 'English Grammar in Use', 'author': 'Raymond Murphy', 'image': 'l1.png', 'price': 499},
        {'name': 'Word Power Made Easy', 'author': 'Norman Lewis', 'image': 'l2.png', 'price': 399},
        {'name': 'Fluent Forever', 'author': 'Gabriel Wyner', 'image': 'l3.png', 'price': 449},
    ]
    return render(request, 'languages.html', {'books': books})

# Horror
def horror(request):
    books = [
        {'name': 'It', 'author': 'Stephen King', 'image': 'h1.png', 'price': 499},
        {'name': 'The Shining', 'author': 'Stephen King', 'image': 'h2.png', 'price': 449},
        {'name': 'Dracula', 'author': 'Bram Stoker', 'image': 'h3.png', 'price': 399},
    ]
    return render(request, 'horror.html', {'books': books})

# Romance
def romance(request):
    books = [
        {'name': 'Pride and Prejudice', 'author': 'Jane Austen', 'image': 'r1.png', 'price': 299},
        {'name': 'Me Before You', 'author': 'Jojo Moyes', 'image': 'r2.png', 'price': 349},
        {'name': 'Outlander', 'author': 'Diana Gabaldon', 'image': 'r3.png', 'price': 399},
    ]
    return render(request, 'romance.html', {'books': books})

# Science
def science(request):
    books = [
        {'name': 'A Brief History of Time', 'author': 'Stephen Hawking', 'image': 'sc1.png', 'price': 399},
        {'name': 'The Selfish Gene', 'author': 'Richard Dawkins', 'image': 'sc2.png', 'price': 349},
        {'name': 'Cosmos', 'author': 'Carl Sagan', 'image': 'sc3.png', 'price': 399},
    ]
    return render(request, 'science.html', {'books': books})

# Self-Help
def self_help(request):
    books = [
        {'name': 'The 7 Habits of Highly Effective People', 'author': 'Stephen R. Covey', 'image': 's1.png', 'price': 399},
        {'name': 'How to Win Friends and Influence People', 'author': 'Dale Carnegie', 'image': 's2.png', 'price': 299},
        {'name': 'Atomic Habits', 'author': 'James Clear', 'image': 's3.png', 'price': 399},
    ]
    return render(request, 'self_help.html', {'books': books})

# Mystery
def mystery(request):
    books = [
        {'name': 'Gone Girl', 'author': 'Gillian Flynn', 'image': 'm1.png', 'price': 399},
        {'name': 'The Girl with the Dragon Tattoo', 'author': 'Stieg Larsson', 'image': 'm2.png', 'price': 449},
        {'name': 'Big Little Lies', 'author': 'Liane Moriarty', 'image': 'm3.png', 'price': 399},
    ]
    return render(request, 'mystery.html', {'books': books})

# Adventure
def adventure(request):
    books = [
        {'name': 'The Hobbit', 'author': 'J.R.R. Tolkien', 'image': 'ad1.png', 'price': 399},
        {'name': 'Treasure Island', 'author': 'Robert Louis Stevenson', 'image': 'ad2.png', 'price': 349},
        {'name': 'The Call of the Wild', 'author': 'Jack London', 'image': 'add3.png', 'price': 299},
    ]
    return render(request, 'adventure.html', {'books': books})

# Poetry
def poetry(request):
    books = [
        {'name': 'The Sun and Her Flowers', 'author': 'Rupi Kaur', 'image': 'p1.png', 'price': 299},
        {'name': 'Milk and Honey', 'author': 'Rupi Kaur', 'image': 'p2.png', 'price': 299},
        {'name': 'The Odyssey', 'author': 'Homer', 'image': 'p3.png', 'price': 349},
    ]
    return render(request, 'poetry.html', {'books': books})

from django.shortcuts import render
# adjust to your Book model

def ai_recommend(request):
    """Return recommendations as a list of dicts. Each dict includes an
    `image_url` pointing to either the Book.img or a static image file when
    available.
    """
    from django.utils.text import slugify
    import os

    query = request.GET.get("q", "").strip()
    recommendations = []

    if query:
        # initial broad search across several fields
        base_qs = (
            Book.objects.filter(title__icontains=query)
            | Book.objects.filter(author__icontains=query)
            | Book.objects.filter(description__icontains=query)
            | Book.objects.filter(category__icontains=query)
        ).distinct()

        # if initial search returns nothing, try broader fallbacks
        if not base_qs.exists():
            import re
            q = query.lower().strip()

            # topic -> category mapping (helpful shortcuts)
            topic_map = {
                'kids': ['Children'],
                'children': ['Children'],
                'child': ['Children'],
                'young': ['Young Adults', 'Young adults', 'Young Adults'],
                'young adults': ['Young Adults'],
                'ya': ['Young Adults'],
                'selfhelp': ['Self-Help', 'Self-help', 'Self Help'],
                'self-help': ['Self-Help'],
                'self help': ['Self-Help'],
                'science': ['Science', 'Non-Fiction'],
                'nonfiction': ['Non-Fiction'],
                'non-fiction': ['Non-Fiction'],
                'fiction': ['Fiction'],
                'romance': ['Romance'],
                'thriller': ['Thriller'],
                'horror': ['Horror'],
                'poetry': ['Poetry'],
                'comics': ['Comics', 'Graphic Novels'],
                'fantasy': ['Fantasy'],
                'history': ['Historical Fiction', 'Non-Fiction'],
            }

            # try direct category mapping
            mapped_cats = []
            if q in topic_map:
                mapped_cats = topic_map[q]

            # token-based search: split query into words and search each word
            tokens = re.findall(r"\w+", q)
            token_qs = Book.objects.none()
            for t in tokens:
                token_qs = token_qs | Book.objects.filter(title__icontains=t)
                token_qs = token_qs | Book.objects.filter(description__icontains=t)
                token_qs = token_qs | Book.objects.filter(author__icontains=t)
                token_qs = token_qs | Book.objects.filter(category__icontains=t)

            # if mapping produced categories, include those books
            mapped_qs = Book.objects.none()
            if mapped_cats:
                mapped_qs = Book.objects.filter(category__in=mapped_cats)

            # combine token_qs and mapped_qs
            combined = (token_qs | mapped_qs).distinct()

            # as last fallback, try more permissive contains on category
            if not combined.exists():
                combined = Book.objects.filter(category__icontains=q)

            base_qs = combined

        # final queryset limited to 20
        qs = base_qs.distinct()[:20]

        # static images folder (development)
        static_images_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')

        # explicit mapping from book title to static image filenames
        title_image_map = {
            'the alchemist': 'top1.png',
            'atomic habits': 's3.png',
            'sapiens': 'nfic1.png',
            "harry potter and the philosopher's stone": 'top2.png',
            'the hobbit': 'ad1.png',
            '1984': 'fic2.png',
            'the great gatsby': 'f3.png',
            'to kill a mockingbird': 'f1.png',
            'the silent patient': 'bs2.png',
            'it ends with us': 'r2.png',
            'the book thief': 'bs3.png',
            'educated': 'nfic2.png',
            'the subtle art of not giving a f*ck': 's1.png',
            'how to win friends and influence people': 's2.png',
            'ikigai': 'p1.png',
            'the psychology of money': 'sc2.png',
            'pride and prejudice': 'r1.png',
            'gone girl': 'm1.png',
            'a brief history of time': 'sc1.png',
            'the selfish gene': 'sc3.png',
        }

        for b in qs:
            # prefer uploaded image
            if getattr(b, 'img') and getattr(b.img, 'url', None):
                img_url = b.img.url
            else:
                # check explicit title mapping first
                mapped = title_image_map.get(b.title.strip().lower()) if b.title else None
                if mapped and os.path.exists(os.path.join(static_images_dir, mapped)):
                    img_url = f"/static/images/{mapped}"
                else:
                    # try slugified filename in static/images
                    slug_name = slugify(b.title)
                    candidate = f"{slug_name}.png"
                    candidate_path = os.path.join(static_images_dir, candidate)
                    if os.path.exists(candidate_path):
                        img_url = f"/static/images/{candidate}"
                    else:
                        # fallback: try first-word filename variations
                        first_word = slugify(b.title.split()[0]) if b.title else ''
                        candidate2 = f"{first_word}.png"
                        if os.path.exists(os.path.join(static_images_dir, candidate2)):
                            img_url = f"/static/images/{candidate2}"
                        else:
                            # last resort: use a generic book image if available
                            default_img = 'bs1.png'
                            if os.path.exists(os.path.join(static_images_dir, default_img)):
                                img_url = f"/static/images/{default_img}"
                            else:
                                img_url = ''

            recommendations.append({
                'title': b.title,
                'author': b.author,
                'price': b.price,
                'image_url': img_url,
                'id': b.id,
            })

    context = {
        "query": query,
        "recommendations": recommendations,
    }
    return render(request, "index.html", context)


def _resolve_image_for_book(b):
    """Return a best-effort image URL for a Book instance (static or uploaded)."""
    static_images_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')

    # 0) prefer explicit static_image field
    if getattr(b, 'static_image', None):
        si = b.static_image.strip()
        if si:
            if si.startswith('/static/'):
                return si
            return f"/static/images/{si}"

    # 1) prefer uploaded image
    if getattr(b, 'img') and getattr(b.img, 'url', None):
        return b.img.url

    title_norm = (b.title or '').strip().lower()

    # 2) try explicit filename by slug or tokens
    slug_name = slugify(b.title) if b.title else ''
    candidates = []
    if slug_name:
        candidates.append(f"{slug_name}.png")
    # tokens
    tokens = re.findall(r"\w+", title_norm)
    for t in tokens[:3]:
        candidates.append(f"{t}.png")

    for c in candidates:
        if os.path.exists(os.path.join(static_images_dir, c)):
            return f"/static/images/{c}"

    # 3) fallback generic
    for fallback in ['bs1.png', 'top1.png', 'f1.png']:
        if os.path.exists(os.path.join(static_images_dir, fallback)):
            return f"/static/images/{fallback}"

    return ''


def search_results(request):
    """Search view: redirect users to a dedicated results page showing books
    that match the title, author, description, or category.
    """
    q = request.GET.get('q', '').strip()
    results = []

    if q:
        qs = (
            Book.objects.filter(title__icontains=q)
            | Book.objects.filter(author__icontains=q)
            | Book.objects.filter(description__icontains=q)
            | Book.objects.filter(category__icontains=q)
        ).distinct()

        # If no matches, broaden by tokens and simple topic mapping
        if not qs.exists():
            tokens = re.findall(r"\w+", q.lower())
            token_qs = Book.objects.none()
            for t in tokens:
                token_qs = token_qs | Book.objects.filter(title__icontains=t)
                token_qs = token_qs | Book.objects.filter(author__icontains=t)
                token_qs = token_qs | Book.objects.filter(category__icontains=t)

            qs = token_qs.distinct()

        for b in qs:
            results.append({
                'id': b.id,
                'title': b.title,
                'author': b.author,
                'price': getattr(b, 'price', ''),
                'image_url': _resolve_image_for_book(b),
            })

    return render(request, 'search_results.html', {'query': q, 'results': results})


@login_required
def remove_cart_item(request, item_id):
    """Remove a cart item belonging to the logged-in user.

    Accepts POST requests only; redirects back to the cart page afterwards.
    """
    if request.method != 'POST':
        return redirect('view_cart')

    try:
        item = Cart.objects.get(pk=item_id, user=request.user)
    except Cart.DoesNotExist:
        messages.error(request, 'Cart item not found.')
        return redirect('view_cart')

    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('view_cart')


from django.db.models import Q
from django.utils.text import slugify
import os

from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

# Fallback hardcoded books per category (used when DB has no entries for a category)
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


def category_type(request, type):
    """Render a category page showing books that match the provided `type`.
    The `type` URL segment may use hyphens/underscores; we normalize it and
    search `Book` by category, title, description and author.
    """
    term = (type or '').replace('-', ' ').replace('_', ' ').strip()
    # normalized forms for lookup
    term_key = term.lower()
    term_nospace = term_key.replace(' ', '')
    term_nounder = term_key.replace(' ', '_')
    term_nohyphen = term_key.replace('-', '')
    term_hyphen_under = term_key.replace('-', '_')
    term_map = {
        'fiction': ['Fiction'],
        'nonfiction': ['Non-Fiction', 'Non Fiction', 'NonFiction'],
        'nonfiction': ['Non-Fiction', 'Non Fiction', 'NonFiction'],
        'academics': ['Academics', 'Academic'],
        'children': ['Children', 'Kids'],
        'comics': ['Comics', 'Graphic Novels'],
        'youngadults': ['Young Adults', 'YA'],
        'young_adults': ['Young Adults', 'YA'],
        'languages': ['Languages', 'Language'],
        'horror': ['Horror'],
        'romance': ['Romance'],
        'science': ['Science', 'Non-Fiction'],
        'selfhelp': ['Self-Help', 'Self Help'],
        'self-help': ['Self-Help', 'Self Help'],
        'mystery': ['Mystery', 'Thriller'],
        'adventure': ['Adventure'],
        'poetry': ['Poetry'],
    }


    mapped = term_map.get(term_key, [])

    # If a hardcoded fallback list exists for this category, prefer it
    fallback_keys = [term_key, term_nospace, term_nounder, term_nohyphen, term_hyphen_under]
    fallback_list = None
    for k in fallback_keys:
        if k in CATEGORY_FALLBACKS:
            fallback_list = CATEGORY_FALLBACKS[k]
            break

    # If a hardcoded fallback list exists for this category, use it
    # unconditionally. The app should display the three books defined
    # in `CATEGORY_FALLBACKS` (title, author, price, and image) and
    # should not mix in DB results for deterministic behavior.
    if fallback_list:
        books = []
        for fb in fallback_list:
            img = fb.get('image')
            img_url = f"/static/images/{img}" if img else ''
            books.append({
                'title': fb.get('title'),
                'author': fb.get('author'),
                'price': fb.get('price'),
                'image_url': img_url,
            })
        return render(request, 'category_type.html', {'type': term, 'books': books})

    qs = Book.objects.none()
    if mapped:
        qs = Book.objects.filter(category__in=mapped)

    # fallback to broader contains search when no mapping or fallback
    if not qs.exists() and not fallback_list:
        qs = Book.objects.filter(
            Q(category__icontains=term) | Q(title__icontains=term) | Q(description__icontains=term) | Q(author__icontains=term)
        ).distinct()

    # final fallback: tokenized search on words (only if no fallback_list)
    if not qs.exists() and not fallback_list:
        import re
        tokens = re.findall(r"\w+", term.lower())
        token_qs = Book.objects.none()
        for t in tokens:
            token_qs = token_qs | Book.objects.filter(title__icontains=t)
            token_qs = token_qs | Book.objects.filter(description__icontains=t)
            token_qs = token_qs | Book.objects.filter(author__icontains=t)
            token_qs = token_qs | Book.objects.filter(category__icontains=t)
        qs = token_qs.distinct()

    # prepare static image lookup
    static_images_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')
    static_files = []
    if os.path.isdir(static_images_dir):
        for fname in os.listdir(static_images_dir):
            if fname.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                static_files.append(fname)

    title_image_map = {
        'the alchemist': 'top1.png',
        'atomic habits': 's3.png',
        'sapiens': 'nfic1.png',
        "harry potter and the philosopher's stone": 'top2.png',
        'the hobbit': 'ad1.png',
        '1984': 'fic2.png',
        'the great gatsby': 'f3.png',
        'to kill a mockingbird': 'f1.png',
        'the silent patient': 'bs2.png',
        'it ends with us': 'r2.png',
        'the book thief': 'bs3.png',
        'educated': 'nfic2.png',
        'the subtle art of not giving a f*ck': 's1.png',
        'how to win friends and influence people': 's2.png',
        'ikigai': 'p1.png',
        'the psychology of money': 'sc2.png',
        'pride and prejudice': 'r1.png',
        'gone girl': 'm1.png',
        'a brief history of time': 'sc1.png',
        'the selfish gene': 'sc3.png',
    }

    def resolve_image(b):
        # prefer explicit static_image field
        if getattr(b, 'static_image', None):
            si = b.static_image.strip()
            if si:
                if si.startswith('/static/'):
                    return si
                return f"/static/images/{si}"

        if getattr(b, 'img') and getattr(b.img, 'url', None):
            return b.img.url
        title_norm = b.title.strip().lower() if b.title else ''
        mapped = title_image_map.get(title_norm)
        if mapped and mapped in static_files:
            return f"/static/images/{mapped}"

        # try slug and tokens
        slug_name = slugify(b.title) if b.title else ''
        for sf in static_files:
            if sf.lower().startswith(slug_name):
                return f"/static/images/{sf}"
        # token match
        import re
        tokens = re.findall(r"\w+", title_norm)
        for sf in static_files:
            base = os.path.splitext(sf)[0].lower()
            for t in tokens:
                if t and (t in base or base in t):
                    return f"/static/images/{sf}"

        # fallback
        for fallback in ['bs1.png', 'top1.png', 'f1.png']:
            if fallback in static_files:
                return f"/static/images/{fallback}"
        return ''

    books = []
    for b in qs:
        books.append({
            'title': b.title,
            'author': b.author,
            'price': b.price,
            'image_url': resolve_image(b),
            'id': b.id,
        })

    # If DB returned no books, try fallback hardcoded list for this category
    if not books:
        key = term.replace(' ', '_').lower()
        fallback = CATEGORY_FALLBACKS.get(key) or CATEGORY_FALLBACKS.get(term.lower())
        if fallback:
            books = []
            for fb in fallback:
                img = fb.get('image')
                img_url = f"/static/images/{img}" if img else ''
                books.append({
                    'title': fb.get('title'),
                    'author': fb.get('author'),
                    'price': fb.get('price'),
                    'image_url': img_url,
                })

    return render(request, 'category_type.html', {'type': term, 'books': books})


def _resolve_image_for_book(b):
    """Helper to return an image URL for a Book instance.
    Prefers uploaded `img` then looks up static images by title tokens and known mappings.
    """
    import re
    # prefer explicit static_image
    if getattr(b, 'static_image', None):
        si = b.static_image.strip()
        if si:
            if si.startswith('/static/'):
                return si
            return f"/static/images/{si}"

    # prefer uploaded image
    if getattr(b, 'img') and getattr(b.img, 'url', None):
        return b.img.url

    static_images_dir = os.path.join(os.path.dirname(__file__), 'static', 'images')
    static_files = []
    if os.path.isdir(static_images_dir):
        for fname in os.listdir(static_images_dir):
            if fname.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                static_files.append(fname)

    title_image_map = {
        'the alchemist': 'top1.png',
        'atomic habits': 's3.png',
        'sapiens': 'nfic1.png',
        'harry potter and the philosopher\'s stone': 'top2.png',
        'the hobbit': 'ad1.png',
        '1984': 'fic2.png',
        'the great gatsby': 'f3.png',
        'to kill a mockingbird': 'f1.png',
        'the silent patient': 'bs2.png',
        'it ends with us': 'r2.png',
        'the book thief': 'bs3.png',
        'educated': 'nfic2.png',
        'the subtle art of not giving a f*ck': 's1.png',
        'how to win friends and influence people': 's2.png',
        'ikigai': 'p1.png',
        'the psychology of money': 'sc2.png',
        'pride and prejudice': 'r1.png',
        'gone girl': 'm1.png',
        'a brief history of time': 'sc1.png',
        'the selfish gene': 'sc3.png',
    }

    title_norm = b.title.strip().lower() if b.title else ''
    mapped = title_image_map.get(title_norm)
    if mapped and mapped in static_files:
        return f"/static/images/{mapped}"

    # token-based match
    tokens = re.findall(r"\w+", title_norm)
    for sf in static_files:
        base = os.path.splitext(sf)[0].lower()
        for t in tokens:
            if t and (t in base or base in t):
                return f"/static/images/{sf}"

    # slug match
    slug_name = slugify(b.title) if b.title else ''
    for sf in static_files:
        if sf.lower().startswith(slug_name):
            return f"/static/images/{sf}"

    # fallback
    for fallback in ['bs1.png', 'top1.png', 'f1.png']:
        if fallback in static_files:
            return f"/static/images/{fallback}"
    return ''


def shop(request):
    """Show one representative book per category with Add to Cart / Buy Now buttons."""
    # collect categories from DB (exclude blank)
    cats = Book.objects.values_list('category', flat=True).distinct()
    cats = [c for c in cats if c]

    books = []
    for cat in cats:
        b = Book.objects.filter(category__iexact=cat).order_by('id').first()
        if b:
            books.append({
                'title': b.title,
                'author': b.author,
                'price': b.price,
                'image_url': _resolve_image_for_book(b),
            })

    # if no books found (empty DB), provide a few fallbacks (from static images)
    if not books:
        # fallback hardcoded set
        books = [
            {'title': 'The Alchemist', 'author': 'Paulo Coelho', 'price': 299, 'image_url': '/static/images/top1.png'},
            {'title': 'Atomic Habits', 'author': 'James Clear', 'price': 499, 'image_url': '/static/images/s3.png'},
            {'title': 'Sapiens', 'author': 'Yuval Noah Harari', 'price': 450, 'image_url': '/static/images/nfic1.png'},
        ]

    return render(request, 'shop.html', {'books': books})


# --- Stubs for pages referenced in `urls.py` but not yet implemented ---
def na_fiction(request):
    return render(request, 'new_arrivals/fiction.html')

def na_nonfiction(request):
    return render(request, 'new_arrivals/nonfiction.html')

def na_academic(request):
    return render(request, 'new_arrivals/academic.html')

def new_arrivals(request):
    return render(request, 'new_arrivals.html')

def new_arrivals_type(request, type):
    # support specific new-arrivals sub-pages
    if type in ('latest-fiction', 'latest_fiction'):
        books = [
            {'id': 11, 'name': 'The Midnight Library', 'author': 'Matt Haig', 'image': 'n1.png', 'price': 299},
            {'id': 12, 'name': 'Project Hail Mary', 'author': 'Andy Weir', 'image': 'n2.png', 'price': 399},
        ]
        return render(request, 'new_arrivals/latest_fiction.html', {'books': books})

    if type in ('latest-non-fiction', 'latest_nonfiction', 'latest_nonfiction'):
        books = [
            {'id': 13, 'name': 'Atomic Habits', 'author': 'James Clear', 'image': 's3.png', 'price': 499},
            {'id': 14, 'name': 'Sapiens', 'author': 'Yuval Noah Harari', 'image': 'nfic1.png', 'price': 599},
        ]
        return render(request, 'new_arrivals/latest_nonfiction.html', {'books': books})

    if type in ('new-academic', 'academic', 'new_academic'):
        books = [
            {'id': 15, 'name': 'Calculus', 'author': 'James Stewart', 'image': 'aca1.png', 'price': 599},
            {'id': 16, 'name': 'Organic Chemistry', 'author': 'Paula Bruice', 'image': 'aca3.png', 'price': 799},
        ]
        return render(request, 'new_arrivals/new_academic.html', {'books': books})

    # default to generic page
    return render(request, 'new_arrivals.html', {'type': type})

def login_page(request):
    return render(request, 'login.html')

def login_user(request):
    from django.contrib import messages

    if request.method != 'POST':
        return redirect('login_page')

    username = request.POST.get('username', '').strip()
    password = request.POST.get('password', '')

    user = authenticate(request, username=username, password=password)
    if user is not None:
        auth_login(request, user)
        messages.success(request, 'Logged in successfully.')
        return redirect('home')
    else:
        messages.error(request, 'Invalid username or password.')
        return redirect('login_page')

def register_page(request):
    # Render the project's existing registration template `register_page.html`.
    # The user requested edits be made to that file specifically.
    return render(request, 'register_page.html')

def register_user(request):
    """Handle POST from registration form and create a new Django User.
    Expected POST fields: username, email, password1, password2
    On success: auto-login the user and redirect to home.
    """
    from django.contrib import messages

    if request.method != 'POST':
        return redirect('register_page')

    username = request.POST.get('username', '').strip()
    email = request.POST.get('email', '').strip()
    password1 = request.POST.get('password1', '')
    password2 = request.POST.get('password2', '')

    if not username or not password1:
        messages.error(request, 'Username and password are required.')
        return redirect('register_page')

    if password1 != password2:
        messages.error(request, 'Passwords do not match.')
        return redirect('register_page')

    if User.objects.filter(username=username).exists():
        messages.error(request, 'Username already taken.')
        return redirect('register_page')

    user = User.objects.create_user(username=username, email=email, password=password1)
    user.save()

    # auto-login
    user = authenticate(request, username=username, password=password1)
    if user:
        auth_login(request, user)
        messages.success(request, 'Registration successful. You are now logged in.')
        return redirect('home')

    return redirect('login_page')


def logout_view(request):
    """Log out current user and redirect to home."""
    auth_logout(request)
    return redirect('home')

def cart(request):
    return render(request, 'cart.html')

def saved_items(request):
    return render(request, 'saved_items.html')

def wishlist(request):
    return render(request, 'wishlist.html')


def top10(request):
    return render(request, 'best_sellers/top_10.html')

def most_reviewed(request):
    return render(request, 'best_sellers/most_reviewed.html')

def editors_choice(request):
    return render(request, 'best_sellers/editors_choice.html')

def best_seller_type(request, type):
    if type == "top-10":
        return render(request, "top_10.html")
    elif type == "most-reviewed":
        return render(request, "most_reviewed.html")
    elif type == "editors-choice":
        return render(request, "editors_choice.html")
    else:
        return HttpResponse("Invalid page")

@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    cart_total = sum(item.book.price * item.quantity for item in cart_items)

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'cart_total': cart_total
    })



# Top 10 Best Sellers (hardcoded 3 books)
def best_sellers_type(request, type):
    # Support multiple best-sellers sub-pages
    if type == "top-10":
        books = [
            {'id': 1, 'name': 'The Alchemist', 'author': 'Paulo Coelho', 'image': 'top1.png', 'price': 299},
            {'id': 2, 'name': 'Atomic Habits', 'author': 'James Clear', 'image': 's3.png', 'price': 499},
            {'id': 3, 'name': 'Harry Potter & The Sorcerer’s Stone', 'author': 'J.K. Rowling', 'image': 'top2.png', 'price': 399},
        ]
        return render(request, "best_sellers/top_10.html", {'books': books})

    if type == 'most-reviewed' or type == 'most_reviewed' or type == 'most_reviewed':
        # sample most reviewed list
        books = [
            {'id': 4, 'name': 'The Silent Patient', 'author': 'Alex Michaelides', 'image': 'bs2.png', 'price': 349},
            {'id': 5, 'name': 'The Book Thief', 'author': 'Markus Zusak', 'image': 'bs3.png', 'price': 329},
            {'id': 6, 'name': 'Gone Girl', 'author': 'Gillian Flynn', 'image': 'm1.png', 'price': 399},
        ]
        return render(request, "best_sellers/most_reviewed.html", {'books': books})

    if type == 'editors-choice' or type == 'editors-choice' or type == 'editors_choice':
        books = [
            {'id': 7, 'name': 'Sapiens', 'author': 'Yuval Noah Harari', 'image': 'nfic1.png', 'price': 499},
            {'id': 8, 'name': 'Educated', 'author': 'Tara Westover', 'image': 'nfic2.png', 'price': 399},
            {'id': 9, 'name': 'The Subtle Art of Not Giving a F*ck', 'author': 'Mark Manson', 'image': 's1.png', 'price': 299},
        ]
        return render(request, "best_sellers/editors_choice.html", {'books': books})

    return HttpResponse("Invalid page")

# Add to Cart (without DB Book)
# Add to Cart
@login_required
def add_to_cart(request, book_id):
    # Hardcoded top 3 books
    books = [
        {'id': 1, 'name': 'The Alchemist', 'author': 'Paulo Coelho', 'price': 299},
        {'id': 2, 'name': 'Atomic Habits', 'author': 'James Clear', 'price': 499},
        {'id': 3, 'name': 'Harry Potter & The Sorcerer’s Stone', 'author': 'J.K. Rowling', 'price': 399},
    ]

    # Find the book
    book = next((b for b in books if b['id'] == book_id), None)
    if not book:
        return redirect('best_sellers')

    # Add to cart for logged-in user
    Cart.objects.create(
        user=request.user,
        book_name=book['name'],
        book_author=book['author'],
        price=book['price']
    )

    # Redirect to cart page
    return redirect('view_cart')


# View Cart
@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    cart_total = sum(item.total_price() for item in cart_items)
    return render(request, 'view_cart.html', {'cart_items': cart_items, 'cart_total': cart_total})
# Buy Now (same as above, but paid=True)
@login_required
def buy_now(request, book_id):
    books = {
        1: {'name': 'The Alchemist', 'author': 'Paulo Coelho', 'price': 299},
        2: {'name': 'Atomic Habits', 'author': 'James Clear', 'price': 499},
        3: {'name': 'Harry Potter & The Sorcerer’s Stone', 'author': 'J.K. Rowling', 'price': 399},
    }

    book = books.get(book_id)
    if not book:
        return HttpResponse("Book not found")

    Order.objects.create(
        user=request.user,
        book_name=book['name'],
        book_author=book['author'],
        price=book['price'],
        paid=True
    )

    return redirect('view_cart')


# POST endpoint: accept book details from template forms and add to cart
@login_required
def add_to_cart_post(request):
    if request.method != 'POST':
        return redirect('best_sellers')

    name = request.POST.get('name')
    author = request.POST.get('author')
    price = request.POST.get('price')
    quantity = int(request.POST.get('quantity', '1') or 1)

    try:
        price_val = float(price)
    except (TypeError, ValueError):
        price_val = 0

    Cart.objects.create(
        user=request.user,
        book_name=name or 'Unknown',
        book_author=author or 'Unknown',
        price=price_val,
        quantity=quantity
    )

    return redirect('view_cart')


# POST endpoint: accept book details and create a paid Order
@login_required
def buy_now_post(request):
    if request.method != 'POST':
        return redirect('best_sellers')

    name = request.POST.get('name')
    author = request.POST.get('author')
    price = request.POST.get('price')
    quantity = int(request.POST.get('quantity', '1') or 1)

    try:
        price_val = float(price)
    except (TypeError, ValueError):
        price_val = 0

    Order.objects.create(
        user=request.user,
        book_name=name or 'Unknown',
        book_author=author or 'Unknown',
        price=price_val,
        quantity=quantity,
        paid=True
    )

    return redirect('view_cart')


@login_required
def checkout(request):
    """Render payment method selection page."""
    # payment options: we'll present names + emoji symbols
    payment_methods = [
        {'id': 'upi', 'name': 'UPI', 'symbol': '🔗'},
        {'id': 'phonepe', 'name': 'PhonePe', 'symbol': '📱'},
        {'id': 'googlepay', 'name': 'Google Pay', 'symbol': '🅖'},
        {'id': 'paytm', 'name': 'Paytm', 'symbol': '🅿️'},
        {'id': 'cod', 'name': 'Cash on Delivery', 'symbol': '💵'},
    ]
    return render(request, 'checkout.html', {'payment_methods': payment_methods})


@login_required
def proceed_to_order(request):
    """Accept selected payment method and redirect to order details form."""
    if request.method != 'POST':
        return redirect('checkout')

    selected = request.POST.get('payment_method')
    if not selected:
        # no selection - redirect back
        return redirect('checkout')

    # store selection in session
    request.session['payment_method'] = selected
    return redirect('order_details')


@login_required
def order_details(request):
    """Render form to collect name, phone, address before placing order."""
    payment_method = request.session.get('payment_method', '')
    cart_items = Cart.objects.filter(user=request.user)
    cart_total = sum(item.total_price() for item in cart_items)
    return render(request, 'order_details.html', {
        'payment_method': payment_method,
        'cart_items': cart_items,
        'cart_total': cart_total,
    })


@login_required
def place_order(request):
    """Handle placing the order: create Order records, clear cart, redirect to confirmation."""
    if request.method != 'POST':
        return redirect('order_details')

    name = request.POST.get('name', '').strip()
    phone = request.POST.get('phone', '').strip()
    address = request.POST.get('address', '').strip()
    payment_method = request.session.get('payment_method', 'cod')

    # basic validation
    if not name or not phone or not address:
        from django.contrib import messages
        messages.error(request, 'Please fill in all required fields.')
        return redirect('order_details')

    # Create Order entries for each cart item
    cart_items = Cart.objects.filter(user=request.user)
    for item in cart_items:
        Order.objects.create(
            user=request.user,
            book_name=item.book_name,
            book_author=item.book_author,
            price=item.price,
            quantity=item.quantity,
            paid=(payment_method != 'cod')
        )

    # clear cart
    cart_items.delete()

    # store order meta in session to show on confirmation
    request.session['last_order_count'] = len(cart_items)
    request.session['last_payment_method'] = payment_method

    return redirect('order_confirmation')


@login_required
def order_confirmation(request):
    """Show a confirmation page with a success tick popup."""
    payment_method = request.session.get('last_payment_method', '')
    # clear session keys that were used
    request.session.pop('payment_method', None)
    request.session.pop('last_order_count', None)
    request.session.pop('last_payment_method', None)

    return render(request, 'order_confirmation.html', {'payment_method': payment_method})


# -------------------- STATIC / INFO PAGES --------------------
def privacy_policy(request):
    return render(request, 'privacy.html')


def terms_of_service(request):
    return render(request, 'terms.html')


def about_us(request):
    return render(request, 'about.html')


def contact_us(request):
    return render(request, 'contact.html')

