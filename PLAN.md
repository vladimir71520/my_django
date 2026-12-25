markdown

# План создания Django-проекта magnat

## Этап 1. Подготовка окружения

### Шаг 1. Проверить, что PostgreSQL жив
```bash
pg_isready

Ожидаемо: accepting connections. Если нет — Этап 6.
Шаг 2. Сменить пароль пользователя БД и пересоздать базу
bash

openssl rand -base64 24
sudo -i -u postgres psql

sql

ALTER ROLE magnat_user WITH PASSWORD 'НОВЫЙ_ПАРОЛЬ';
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = 'magnat_db' AND pid <> pg_backend_pid();
DROP DATABASE IF EXISTS magnat_db;
CREATE DATABASE magnat_db OWNER magnat_user ENCODING 'UTF8';
\q

bash

exit

Шаг 3. Проверить, что база создана правильно
bash

sudo -i -u postgres psql -c "SELECT datname, pg_encoding_to_char(encoding) AS enc, pg_get_userbyid(datdba) AS owner FROM pg_database WHERE datname='magnat_db';"

Ожидаемо: magnat_db | UTF8 | magnat_user.
Шаг 4. Проверить подключение под magnat_user
bash

PGPASSWORD='НОВЫЙ_ПАРОЛЬ' psql -h 127.0.0.1 -U magnat_user -d magnat_db -c "SELECT current_user, current_database();"

Ожидаемо: magnat_user | magnat_db.
Этап 2. Каркас проекта
Шаг 5. Создать папку проекта
bash

mkdir -p ~/project/stepic/django
cd ~/project/stepic/django

Шаг 6. Git + .gitignore
bash

git init
git branch -M main

cat > .gitignore <<'EOF'
.venv/
__pycache__/
*.pyc
*.sqlite3
.env
*.log
media/
EOF

Шаг 7. Виртуальное окружение и зависимости
bash

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install django python-dotenv "psycopg[binary]" Pillow
pip freeze > requirements.txt

Проверка: which python → путь внутри .venv.
Шаг 8. Создать Django-проект
bash

django-admin startproject magnat .
tree -I '.venv|__pycache__|*.pyc'

Ожидаемо: magnat/, manage.py, requirements.txt, .gitignore, .venv/.
Этап 3. Настройка БД в Django
Шаг 9. Создать .env
bash

cat > .env <<'EOF'
DB_NAME=magnat_db
DB_USER=magnat_user
DB_PASSWORD=НОВЫЙ_ПАРОЛЬ
DB_HOST=127.0.0.1
DB_PORT=5432
EOF

Проверка: git check-ignore -v .env → строка из .gitignore.
Шаг 10. Правка magnat/settings.py

    вверху: import os, from dotenv import load_dotenv, load_dotenv()

    DATABASES → PostgreSQL с чтением из os.environ

    INSTALLED_APPS → добавить 'product'

    MEDIA_URL = "/media/", MEDIA_ROOT = BASE_DIR / "media"

Шаг 11. Проверка настроек и подключения
bash

python manage.py check
python manage.py shell -c "from django.conf import settings; print(settings.DATABASES['default'])"
python manage.py dbshell

Ожидаемо: no issues, словарь с postgresql/magnat_db/magnat_user, psql открывается (\q для выхода).
Этап 4. Миграции и суперпользователь
Шаг 12. Применить миграции на чистую БД
bash

python manage.py migrate

Ожидаемо: все Applying ... OK. --fake-initial не нужен.

Проверка таблиц:
bash

sudo -i -u postgres psql -d magnat_db -c "\dt"

Должны быть django_migrations, auth_user, django_content_type, django_session, django_admin_log и т.д.
Шаг 13. Создать суперпользователя
bash

python manage.py createsuperuser

Username admin, пароль любой (если слабый — подтвердить y).
Шаг 14. Запустить сервер и проверить
bash

python manage.py runserver

Открыть:

    http://127.0.0.1:8000/

    http://127.0.0.1:8000/admin/

Остановить: Ctrl+C.
Этап 5. Фиксация в git и GitHub
Шаг 15. Коммит
bash

git status
git add -A
git commit -m "Init magnat project, clean PostgreSQL DB, env config"

Шаг 16. Привязать remote
bash

git remote add origin https://github.com/vladimir71520/my_django.git
git remote -v

Если origin уже есть: git remote set-url origin <URL>.
Шаг 17. Push
bash

git push -u origin main

При запросе — Personal Access Token (scope repo).

Проверка: на GitHub видны magnat/, manage.py, requirements.txt, .gitignore; .env — нет.
Этап 6. Запуск PostgreSQL в antiX (без systemd)
Шаг 18. Проверить, запущен ли PostgreSQL
bash

pg_isready -h 127.0.0.1 -p 5432

Ожидаемо: accepting connections. Если Connection refused — идём дальше.
Шаг 19. Создать каталог сокетов
bash

sudo mkdir -p /var/run/postgresql
sudo chown postgres:postgres /var/run/postgresql
sudo chmod 2775 /var/run/postgresql

Шаг 20. Запустить PostgreSQL
bash

sudo -u postgres /usr/lib/postgresql/17/bin/pg_ctl \
  -D /var/lib/postgresql/17/main \
  -o "-c config_file=/etc/postgresql/17/main/postgresql.conf" \
  -l /var/lib/postgresql/17/main/startup.log \
  start

Ожидаемо: сервер запущен.
Шаг 21. Проверить, что поднялся
bash

pg_isready -h 127.0.0.1 -p 5432

Ожидаемо: 127.0.0.1:5432 - принимает подключения.
Шаг 22. Если не запускается — смотреть лог
bash

sudo cat /var/lib/postgresql/17/main/startup.log

Типовые причины:
Ошибка в логе	Решение
postgresql.conf: Нет такого файла	добавить -o "-c config_file=..." (шаг 20)
не удалось создать файл блокировки .../postgresql/.s.PGSQL.5432.lock	шаг 19
lock file "postmaster.pid" already exists	ps aux | grep postgres, затем sudo rm -f /var/lib/postgresql/17/main/postmaster.pid
Address already in use	ss -tlnp | grep 5432, остановить процесс
Шаг 23. Скрипт для запуска после перезагрузки

Создать start_pg.sh в корне проекта:
bash

#!/bin/bash
sudo mkdir -p /var/run/postgresql
sudo chown postgres:postgres /var/run/postgresql
sudo chmod 2775 /var/run/postgresql
sudo -u postgres /usr/lib/postgresql/17/bin/pg_ctl \
  -D /var/lib/postgresql/17/main \
  -o "-c config_file=/etc/postgresql/17/main/postgresql.conf" \
  -l /var/lib/postgresql/17/main/startup.log \
  start

bash

chmod +x start_pg.sh

Запуск после перезагрузки: ./start_pg.sh.
Шаг 24. Проверить настройки Django и подключение
bash

python manage.py check
python manage.py migrate

Ожидаемо: no issues, Applying product.0001_initial... OK.
Этап 7. Модели, админка, медиа
Шаг 25. Приложение product
bash

python manage.py startapp product

В settings.py → INSTALLED_APPS добавить 'product'.
Шаг 26. Модели Category и Product (product/models.py)

    Category: name, slug (SlugField, unique), description (TextField, blank), image (ImageField, upload_to="categories/"), is_active (default=True), created_at, updated_at.

    Product: category (ForeignKey, on_delete=PROTECT, related_name="products"), name, sku (unique), slug (SlugField, unique), short_description, description (TextField), price (DecimalField, MinValueValidator(0)), stock (PositiveIntegerField), image (URLField, blank), is_active, created_at, updated_at.

    Meta.ordering = ("name",) у обеих.

    CheckConstraint — параметр condition (не check):

python

constraints = [
    models.CheckConstraint(
        condition=models.Q(price__gte=0),
        name="product_price_gte_0",
    ),
]

Шаг 27. Pillow
bash

python -m pip install Pillow
python -c "import PIL; print(PIL.__version__)"

Шаг 28. Миграции
bash

python manage.py makemigrations product
python manage.py migrate

Ожидаемо: Create model Category, Create model Product, Applying product.0001_initial... OK.
Шаг 29. Админка (product/admin.py)
python

from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "sku", "category", "price", "stock", "is_active", "created_at")
    list_filter = ("category", "is_active")
    search_fields = ("name", "slug", "sku", "category__name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")

Шаг 30. Медиа в settings.py и urls.py

settings.py:
python

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

magnat/urls.py:
python

from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

Шаг 31. Суперпользователь и проверка
bash

python manage.py createsuperuser
python manage.py runserver

Открыть http://127.0.0.1:8000/admin/ → войти → создать категорию → создать товар.

Проверка суперпользователя:
bash

python manage.py shell

python

from django.contrib.auth import get_user_model
User = get_user_model()
list(User.objects.filter(is_superuser=True).values_list('username', 'email'))

Шаг 32. Зафиксировать зависимости
bash

python -m pip freeze > requirements.txt

В requirements.txt должны быть: Django, Pillow, psycopg/psycopg-binary, python-dotenv.

markdown

## Этап 8. Наполнение данными

### Шаг 33. Категории
```bash
python seed_categories.py

Ожидаемо: 6 строк «Создана ...». Идемпотентно (get_or_create по slug).
Категории: drinks, ready-food, ice-cream, fruits, vegetables, bakery.
Шаг 34. Продукты

products.json (60 товаров, category — id 1..6) + seed_products.py:
bash

python seed_products.py

Ожидаемо: 60 строк «Создан ...», «Итого создано: 60 из 60».
Маппинг id → slug — в CATEGORY_MAP. Всем товарам ставится единый IMAGE_URL (image — URLField).
Шаг 35. Фото категорий

Распаковать Архив.zip в media/categories/, переименовать по slug'ам (drinks.png, ...), загрузить через админку (Category → Image).
Django сохраняет копии с суффиксом (drinks_gwpQlxt.png) — это норма; оригиналы без суффикса не используются.
Шаг 36. Проверка
bash

python manage.py shell -c "
from product.models import Category, Product
print('Категорий:', Category.objects.count())
print('Продуктов:', Product.objects.count())
print('Без категории:', Product.objects.filter(category__isnull=True).count())
"

Ожидаемо: 6, 60, 0.
Шаг 37. Git

media/ не в .gitignore — фото коммитятся.
Игнорируются: .venv/, __pycache__/, *.pyc, *.sqlite3, .env, *.log.
Коммитятся: products.json, seed_categories.py, seed_products.py.
bash

git add -A
git commit -m "Add category images, seed scripts, products.json"
git push


Заметки по окружению

    start_pg.sh — исполняемый (chmod +x один раз). После каждой перезагрузки — запускать вручную (./start_pg.sh): systemd в antiX нет.

    products.json — в корне рядом с manage.py; скрипты запускать из корня с активированным .venv.


Шпаргалка после перезагрузки
bash

./start_pg.sh
pg_isready -h 127.0.0.1 -p 5432
source .venv/bin/activate
python manage.py check
python manage.py runserver

