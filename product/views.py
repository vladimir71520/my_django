from django.views.generic import TemplateView
from .models import Category, Product


class HomePageView(TemplateView):
    template_name = "product/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # 1. Все активные категории
        context["categories"] = Category.objects.filter(is_active=True)

        # 2. Читаем GET-параметр
        category_slug = self.request.GET.get("category")

        # 3. По умолчанию — ничего не выбрано
        selected_category = None
        products = Product.objects.none()

        # 4. Если категория выбрана — ищем её и её продукты
        if category_slug:
            selected_category = Category.objects.filter(
                slug=category_slug,
                is_active=True,
            ).first()

            if selected_category is not None:
                products = Product.objects.filter(
                    category=selected_category,
                    is_active=True,
                )

        # 5. Кладём в контекст
        context["selected_category"] = selected_category
        context["products"] = products

        return context