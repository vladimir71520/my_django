1. PostgreSQL запущен, БД `magnat_db`, пользователь `magnat_user`
2. Пароль БД сменён, база пересоздана (UTF8, owner `magnat_user`)
3. Проверка подключения под `magnat_user`
4. `mkdir -p ~/project/stepic/django && cd`
5. `git init && git branch -M main`
6. `.gitignore`: `.venv/`, `__pycache__/`, `*.pyc`, `*.sqlite3`, `.env`, `*.log` (media/ НЕ игнорируется)
7. `python3 -m venv .venv && source .venv/bin/activate`
8. `pip install django python-dotenv "psycopg[binary]" Pillow`
9. `pip freeze > requirements.txt`
10. `django-admin startproject magnat .`
11. `.env`: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
12. `settings.py`: `import os`, `load_dotenv()`, `DATABASES` из `os.environ`
13. `INSTALLED_APPS += 'product'`
14. `MEDIA_URL = "/media/"`, `MEDIA_ROOT = BASE_DIR / "media"`
15. `python manage.py check` → no issues
16. `python manage.py dbshell` → psql открывается
17. `python manage.py migrate`
18. `python manage.py createsuperuser` (admin)
19. `python manage.py runserver` → `/` и `/admin/` открываются
20. `git add -A && git commit -m "Init magnat project..."`
21. `git remote add origin https://github.com/vladimir71520/my_django.git`
22. `git push -u origin main`
23. `.env` не попал в репозиторий
24. `start_pg.sh` (mkdir сокетов, chown, chmod, pg_ctl start)
25. `chmod +x start_pg.sh`
26. После перезагрузки: `./start_pg.sh` → `pg_isready` → accepting
27. `python manage.py startapp product`
28. `Category`: name, slug (unique), description, image (ImageField), is_active, created_at, updated_at
29. `Product`: category (FK, PROTECT, related_name="products"), name, sku (unique), slug (unique), short_description, description, price (Decimal ≥0), stock, image (URLField), is_active, created_at, updated_at
30. `Meta.ordering = ("name",)` у обеих
31. `CheckConstraint(condition=Q(price__gte=0), name="product_price_gte_0")`
32. `Pillow` установлен
33. `makemigrations product && migrate` → `0001_initial`
34. `admin.py`: `CategoryAdmin`, `ProductAdmin` (list_display, list_filter, search_fields, prepopulated_fields, readonly_fields)
35. `magnat/urls.py`: `static(MEDIA_URL, document_root=MEDIA_ROOT)` при `DEBUG`
36. Суперпользователь, проверка через shell
37. `pip freeze > requirements.txt`
38. `seed_categories.py` → 6 категорий (drinks, ready-food, ice-cream, fruits, vegetables, bakery), идемпотентно
39. `products.json` (60 товаров, category id 1..6) + `seed_products.py` → 60 товаров, единый `IMAGE_URL`
40. Фото категорий распакованы в `media/categories/`, загружены через админку
41. Проверка: `Category.objects.count() == 6`, `Product.objects.count() == 60`, без категории — 0
42. Коммит: `Add category images, seed scripts, products.json` + push
43. `Cart`: user (OneToOne, related_name="cart"), created_at, updated_at, `Meta.ordering=("-updated_at",)`, `@property total_price` (Decimal("0"))
44. `CartItem`: cart (FK, related_name="items"), product (FK, related_name="cart_items"), quantity (PositiveIntegerField, default=1, MinValueValidator(1)), `unique_together=("cart","product")`, `Meta.ordering=("product__name",)`, `@property total_price`
45. `BankAccount`: user (OneToOne, related_name="bank_account"), account_number (CharField max_length=20, unique, editable=False), balance (Decimal max_digits=12, decimal_places=2, default=Decimal("0.00"), MinValueValidator(Decimal("0.00"))), `save()` генерирует account_number, `generate_account_number()` через `uuid.uuid4().int` + проверка уникальности
46. Админка: `CartItemInline`, `CartAdmin` (prefetch_related("items__product")), `CartItemAdmin`, `BankAccountAdmin`
47. `makemigrations product && migrate` → `0002_cart_cartitem`, `0003_bankaccount`
48. Проверка `_meta.db_table`: `product_cart`, `product_cartitem`, `product_bankaccount`
49. Коммит: `Add Cart, CartItem, BankAccount models, admin, migrations` + push
50. `HomePageView(TemplateView)` в `product/views.py`, `template_name = "product/home.html"`
51. `get_context_data()`: `categories`, `selected_category`, `products`; GET-параметр `category` (slug); `Product.objects.none()` по умолчанию
52. `product/urls.py`: `path("", HomePageView.as_view(), name="home")`
53. `magnat/urls.py`: `path('', include('product.urls'))`
54. Шаблоны: `product/templates/base.html` (Bootstrap, navbar, `{% block content %}`), `product/templates/product/home.html` (`{% extends 'base.html' %}`, циклы по категориям и продуктам, ссылки `?category={{ category.slug }}`)
55. Проверено: категории с картинками отображаются, продукты фильтруются по категории, без выбора — пусто
56. Коммит: `Add HomePageView, product URLs, templates` + push




Шпаргалка после перезагрузки
bash

./start_pg.sh
pg_isready -h 127.0.0.1 -p 5432
source .venv/bin/activate
python manage.py check
python manage.py runserver