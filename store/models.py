from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# ─── CATEGORY ────────────────────────────────────────────────────────────────

class Category(models.Model):
    CATEGORY_CHOICES = [
        ('iphone',    'iPhone'),
        ('ipad',      'iPad'),
        ('laptop',    'Laptop'),
        ('game_system','Game System'),
        ('playstation','PlayStation'),
        ('macbook',   'MacBook'),
        ('macbook_air','MacBook Air'),
        ('accessory', 'Accessory'),
        ('other',     'Other'),
    ]
    name        = models.CharField(max_length=100)
    slug        = models.SlugField(unique=True)
    category_type = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='other')
    description = models.TextField(blank=True)
    icon        = models.CharField(max_length=50, blank=True, help_text="Bootstrap icon class e.g. bi-phone")
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


# ─── PRODUCT ─────────────────────────────────────────────────────────────────

class Product(models.Model):
    CONDITION_CHOICES = [
        ('new',    'Brand New'),
        ('refurb', 'Refurbished'),
        ('used',   'Used'),
    ]

    category       = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    name           = models.CharField(max_length=200)
    slug           = models.SlugField(unique=True)
    brand          = models.CharField(max_length=100)
    model_number   = models.CharField(max_length=100, blank=True)
    description    = models.TextField()
    price          = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock          = models.PositiveIntegerField(default=0)
    condition      = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='new')
    is_featured    = models.BooleanField(default=False)
    is_active      = models.BooleanField(default=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def effective_price(self):
        return self.discount_price if self.discount_price else self.price

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def primary_image(self):
        img = self.images.filter(is_primary=True).first()
        if not img:
            img = self.images.first()
        return img


class ProductImage(models.Model):
    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image      = models.ImageField(upload_to='products/images/')
    alt_text   = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    uploaded_at= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.product.name}"

    # ✅ TWEAK 1: auto-unset other primary images when one is set
    def save(self, *args, **kwargs):
        if self.is_primary:
            ProductImage.objects.filter(
                product=self.product, is_primary=True
            ).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)


class ProductVideo(models.Model):
    product     = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='videos')
    video       = models.FileField(upload_to='products/videos/')
    title       = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    thumbnail   = models.ImageField(upload_to='products/thumbnails/', null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Video for {self.product.name}"


class ProductSpecification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='specs')
    key     = models.CharField(max_length=100)
    value   = models.CharField(max_length=300)

    def __str__(self):
        return f"{self.product.name} — {self.key}: {self.value}"

    # ✅ TWEAK 2: prevent duplicate spec keys per product
    class Meta:
        unique_together = ('product', 'key')
# ─── REVIEW ──────────────────────────────────────────────────────────────────

class Review(models.Model):
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]

    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    author_name= models.CharField(max_length=100)
    rating     = models.IntegerField(choices=RATING_CHOICES, default=5)
    title      = models.CharField(max_length=200, blank=True)
    body       = models.TextField()
    review_image = models.ImageField(upload_to='reviews/images/', null=True, blank=True)
    review_video = models.FileField(upload_to='reviews/videos/', null=True, blank=True)
    is_approved  = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author_name} — {self.product.name} ({self.rating}★)"


# ─── ORDER ───────────────────────────────────────────────────────────────────

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending',    'Pending'),
        ('confirmed',  'Confirmed'),
        ('processing', 'Processing'),
        ('shipped',    'Shipped'),
        ('delivered',  'Delivered'),
        ('cancelled',  'Cancelled'),
    ]

    PAYMENT_CHOICES = [
        ('cod',         'Cash on Delivery'),
        ('bank',        'Bank Transfer'),
        ('card',        'Credit / Debit Card'),
        ('mobile_money','Mobile Money'),
    ]

    order_number    = models.CharField(max_length=20, unique=True)
    customer_name   = models.CharField(max_length=200)
    customer_email  = models.EmailField()
    customer_phone  = models.CharField(max_length=30)

    # Location fields
    address         = models.TextField()
    city            = models.CharField(max_length=100)
    state           = models.CharField(max_length=100)
    country         = models.CharField(max_length=100, default='Nigeria')
    postal_code     = models.CharField(max_length=20, blank=True)
    latitude        = models.FloatField(null=True, blank=True)
    longitude       = models.FloatField(null=True, blank=True)
    location_label  = models.CharField(max_length=300, blank=True, help_text="Human-readable pinpoint location")

    # Dates
    preferred_delivery_date = models.DateField(null=True, blank=True)
    order_date      = models.DateTimeField(default=timezone.now)

    status          = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method  = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default='cod')
    notes           = models.TextField(blank=True)

    total_amount    = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ['-order_date']

    def __str__(self):
        return f"Order #{self.order_number} — {self.customer_name}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            import random, string
            self.order_number = 'GS-' + ''.join(random.choices(string.digits, k=8))
        super().save(*args, **kwargs)

    @property
    def item_count(self):
        return self.items.count()


class OrderItem(models.Model):
    order    = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product  = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price    = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity}× {self.product.name if self.product else 'Deleted Product'}"

    @property
    def subtotal(self):
        return self.price * self.quantity


# ─── CART (session-based, stored in DB for logged-in users) ──────────────────

from django.db import models
from django.db.models import Sum
from django.core.validators import MinValueValidator

 

from django.db import models
from django.db.models import Sum, F
from django.core.validators import MinValueValidator

from .models import Product


class Cart(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart {self.session_key}"

    @property
    def total(self):
        return self.cart_items.aggregate(
            total=Sum(F("quantity") * F("product__price"))
        )["total"] or 0

    @property
    def item_count(self):
        return self.cart_items.aggregate(
            total=Sum("quantity")
        )["total"] or 0


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity}× {self.product.name}"

    @property
    def subtotal(self):
        price = self.product.discount_price or self.product.price
        return price * self.quantity