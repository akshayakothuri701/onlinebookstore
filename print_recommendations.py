import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','onlinebookstore.settings')
import django
django.setup()
from home.models import Book
from django.utils.text import slugify
import os as _os

static_images_dir = _os.path.join(_os.path.dirname(__file__), 'home', 'static', 'images')

def get_recommendations(query):
    q = query.strip()
    recommendations = []
    if q:
        base_qs = (
            Book.objects.filter(title__icontains=q)
            | Book.objects.filter(author__icontains=q)
            | Book.objects.filter(description__icontains=q)
            | Book.objects.filter(category__icontains=q)
        ).distinct()

        if not base_qs.exists():
            import re
            qq = q.lower().strip()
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
            mapped_cats = []
            if qq in topic_map:
                mapped_cats = topic_map[qq]

            import re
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
            if not combined.exists():
                combined = Book.objects.filter(category__icontains=qq)

            base_qs = combined

        qs = base_qs.distinct()[:20]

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
            if getattr(b, 'img') and getattr(b.img, 'url', None):
                img_url = b.img.url
            else:
                mapped = title_image_map.get(b.title.strip().lower()) if b.title else None
                if mapped and _os.path.exists(_os.path.join(static_images_dir, mapped)):
                    img_url = f"/static/images/{mapped}"
                else:
                    slug_name = slugify(b.title)
                    candidate = f"{slug_name}.png"
                    if _os.path.exists(_os.path.join(static_images_dir, candidate)):
                        img_url = f"/static/images/{candidate}"
                    else:
                        first_word = slugify(b.title.split()[0]) if b.title else ''
                        candidate2 = f"{first_word}.png"
                        if _os.path.exists(_os.path.join(static_images_dir, candidate2)):
                            img_url = f"/static/images/{candidate2}"
                        else:
                            default_img = 'bs1.png'
                            if _os.path.exists(_os.path.join(static_images_dir, default_img)):
                                img_url = f"/static/images/{default_img}"
                            else:
                                img_url = ''
            recommendations.append({'title': b.title, 'author': b.author, 'price': b.price, 'image_url': img_url})
    return recommendations

for term in ['fiction','children','self-help','science','fantasy']:
    recs = get_recommendations(term)
    print('\n== TERM:', term, '->', len(recs), 'results ==')
    for r in recs:
        print(' -', r['title'], '-', r['image_url'])
