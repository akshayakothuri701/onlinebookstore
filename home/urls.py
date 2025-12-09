from django.urls import path
from home import views

urlpatterns = [
    path('', views.home, name='home'),

    # -------------------- CATEGORIES --------------------
    
    # Individual category pages
    path('categories/fiction/', views.cat_fiction, name='fiction'),
    path('categories/nonfiction/', views.cat_nonfiction, name='nonfiction'),
    path('categories/academics/', views.cat_academics, name='academics'),
    path('categories/children/', views.cat_children, name='children'),
    path('categories/comics/', views.cat_comics, name='comics'),
    path('categories/young_adults/', views.cat_young_adults, name='young_adults'),
    path('categories/languages/', views.cat_languages, name='languages'),
    path('categories/horror/', views.cat_horror, name='horror'),
    path('categories/romance/', views.cat_romance, name='romance'),
    path('categories/science/', views.cat_science, name='science'),
    path('categories/self_help/', views.cat_self_help, name='self_help'),
    path('categories/mystery/', views.cat_mystery, name='mystery'),
    path('categories/adventure/', views.cat_adventure, name='adventure'),
    path('categories/poetry/', views.cat_poetry, name='poetry'),
    path('categories/', views.categories, name='categories'),
    path('categories/<str:type>/', views.category_type, name='category_type'),


    # -------------------- BEST SELLERS --------------------
    path('best_sellers/top10/', views.bs_top10, name='bs_top10'),
    path('best_sellers/most_reviewed/', views.bs_most_reviewed, name='bs_most_reviewed'),
    path('best_sellers/editors_choice/', views.bs_editors_choice, name='bs_editors_choice'),
    path('best_sellers/', views.best_sellers, name='best_sellers'),
   # urls.py
    path('best_sellers/<str:type>/', views.best_sellers_type, name='best_sellers_type'),


    # -------------------- NEW ARRIVALS --------------------
    path('new_arrivals/fiction/', views.na_fiction, name='na_fiction'),
    path('new_arrivals/nonfiction/', views.na_nonfiction, name='na_nonfiction'),
    path('new_arrivals/academic/', views.na_academic, name='na_academic'),
    path('new_arrivals/', views.new_arrivals, name='new_arrivals'),
    path('new_arrivals/<str:type>/', views.new_arrivals_type, name='new_arrivals_type'),

    # -------------------- LOGIN / REGISTRATION --------------------
    path('login/', views.login_page, name='login_page'),          # Show login form
    path('login/user/', views.login_user, name='login_user'),     # POST login form
    path('register/', views.register_page, name='register_page'),  # Show registration form
    path('register/user/', views.register_user, name='register_user'),  # POST registration form
    path('logout/', views.logout_view, name='logout'),

    # -------------------- CART PAGES --------------------
    path('cart/', views.cart, name='cart'),
    path('cart/view/', views.view_cart, name='view_cart'),
    path('cart/saved/', views.saved_items, name='saved_items'),
    path('cart/wishlist/', views.wishlist, name='wishlist'),
    # CART PAGES
    path('cart/', views.cart, name='cart'),               # Main cart page
    path('cart/view/', views.view_cart, name='view_cart'),  # View cart items
    path('cart/saved/', views.saved_items, name='saved_items'),  # Saved items
    path('cart/wishlist/', views.wishlist, name='wishlist'),     # Wishlist

    #--------------------Ai--------------------#
    path("ai-recommend/", views.ai_recommend, name="ai_recommend"),
    path('shop/', views.shop, name='shop'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout/proceed/', views.proceed_to_order, name='proceed_to_order'),
    path('order/details/', views.order_details, name='order_details'),
    path('order/place/', views.place_order, name='place_order'),
    path('order/confirmation/', views.order_confirmation, name='order_confirmation'),
    # Static info pages
    path('privacy/', views.privacy_policy, name='privacy'),
    path('terms/', views.terms_of_service, name='terms'),
    path('about/', views.about_us, name='about'),
    path('contact/', views.contact_us, name='contact'),
    #----add to cart & buynow-------#
    path('add_to_cart/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('buy_now/<int:book_id>/', views.buy_now, name='buy_now'),
    # POST endpoints that accept book details from templates
    path('add_to_cart/', views.add_to_cart_post, name='add_to_cart_post'),
    path('buy_now/', views.buy_now_post, name='buy_now_post'),

    # Search results page
    path('search/', views.search_results, name='search'),
    # Remove cart item
    path('cart/remove/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),

    path('best-sellers/top-10/', views.top10, name='top_10'),
    path('best-sellers/most-reviewed/', views.most_reviewed, name='most_reviewed'),
    path('best-sellers/editors-choice/', views.editors_choice, name='editors_choice'),
    path('cart/view/', views.view_cart, name='view_cart'),

]
