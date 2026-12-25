import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

class Category(models.Model):
    name = models.CharField("Название", max_length=150)
    slug = models.SlugField("Слаг", max_length=160, unique=True)
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Изображение", upload_to="categories/")
    is_active = models.BooleanField("Активна", default=True)
    created_at = models.DateTimeField("Создано", default=timezone.now, editable=False)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ("name",)

    def __str__(self) -> str:
        return self.name

class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Категория"
    )
    name = models.CharField("Название", max_length=200)
    sku = models.CharField("Артикул", max_length=50, unique=True)
    slug = models.SlugField("Слаг", max_length=210, unique=True)
    short_description = models.CharField("Краткое описание", max_length=300, blank=True)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField(
        "Цена",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    stock = models.PositiveIntegerField("Остаток на складе", default=0)
    image = models.URLField("Изображение", blank=True)
    is_active = models.BooleanField("Активен", default=True)
    created_at = models.DateTimeField("Создано", default=timezone.now, editable=False)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ("name",)
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name="product_price_gte_0",
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Cart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cart",
        verbose_name="Пользователь",
    )
    created_at = models.DateTimeField("Создано", default=timezone.now)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Корзина"
        verbose_name_plural = "Корзины"
        ordering = ("-updated_at",)

    def __str__(self) -> str:
        return f"Корзина пользователя {self.user}"

    @property
    def total_price(self):
        return sum((item.total_price for item in self.items.all()), Decimal("0"))


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Корзина"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="cart_items",
        verbose_name="Товар"
    )
    quantity = models.PositiveIntegerField("Количество", default=1, validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Элемент корзины"
        verbose_name_plural = "Элементы корзины"
        unique_together = ("cart", "product")
        ordering = ("product__name",)

    def __str__(self) -> str:
        return f"{self.product.name} ({self.quantity} шт.)"

    @property
    def total_price(self):
        return self.product.price * self.quantity


class BankAccount(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="bank_account",
        verbose_name="Пользователь"
        )
    account_number = models.CharField(max_length=20, unique=True, editable=False)
    balance = models.DecimalField(
        "Баланс",
        max_digits=12, 
        decimal_places=2, 
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    class Meta:
        verbose_name = "Банковский счёт"
        verbose_name_plural = "Банковские счета"
        ordering = ("user__username",)

    def save(self, *args, **kwargs):
        if not self.account_number:
            self.account_number = self.generate_account_number()
        super().save(*args, **kwargs)
    
    def generate_account_number(self):
        while True:
            number = str(uuid.uuid4().int)[:16]
            if not BankAccount.objects.filter(account_number=number).exists():
                return number

    def __str__(self) -> str:
        return f"{self.user.username} - {self.account_number} ({self.balance} ₽)"