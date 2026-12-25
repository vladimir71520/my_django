import os, json, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "magnat.settings")
django.setup()

from product.models import Category, Product

IMAGE_URL = "https://media.delitea.se/product-images/XL/coca-cola-classic-burk-33cl-3.jpg"

CATEGORY_MAP = {
    1: "drinks",
    2: "ready-food",
    3: "ice-cream",
    4: "fruits",
    5: "vegetables",
    6: "bakery",
}

with open("products.json", encoding="utf-8") as f:
    data = json.load(f)

created_count = 0
for item in data:
    cat_slug = CATEGORY_MAP[item["category"]]
    category = Category.objects.get(slug=cat_slug)
    obj, created = Product.objects.get_or_create(
        sku=item["sku"],
        defaults={
            "category": category,
            "name": item["name"],
            "slug": item["slug"],
            "short_description": item.get("short_description", ""),
            "description": item.get("description", ""),
            "price": item["price"],
            "stock": item.get("stock", 0),
            "image": IMAGE_URL,
            "is_active": item.get("is_active", True),
        },
    )
    if created:
        created_count += 1
        print("Создан:", obj.name)
    else:
        print("Уже есть:", obj.name)

print(f"\nИтого создано: {created_count} из {len(data)}")
