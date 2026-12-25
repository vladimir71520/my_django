import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "magnat.settings")
django.setup()

from product.models import Category

CATEGORIES = [
    ("Напитки", "drinks", "Различные освежающие напитки: соки, газированные и минеральные воды."),
    ("Готовая еда", "ready-food", "Вкусные блюда быстрого приготовления для перекуса и обеда."),
    ("Мороженое", "ice-cream", "Сладкие десерты разных вкусов: пломбир, шоколадное и фруктовое мороженое."),
    ("Фрукты", "fruits", "Свежие и сочные фрукты для здорового питания."),
    ("Овощи", "vegetables", "Полезные и натуральные овощи для приготовления блюд."),
    ("Выпечка", "bakery", "Хлеб, булочки и сладкая выпечка на каждый день."),
]

for name, slug, desc in CATEGORIES:
    obj, created = Category.objects.get_or_create(
        slug=slug,
        defaults={"name": name, "description": desc, "is_active": True},
    )
    print(("Создана" if created else "Уже есть"), obj.name)