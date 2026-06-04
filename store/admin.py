from django.contrib import admin
from .models import (
    Category,
    Product,
    ProductImage,
    ProductVideo,
    ProductSpecification,
    Review,
    Order,
    OrderItem,
    Cart,
    CartItem
)

# ───────────────── CATEGORY ─────────────────

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category_type', 'created_at')
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ('name',)


# ───────────────── PRODUCT ─────────────────

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

class ProductVideoInline(admin.TabularInline):
    model = ProductVideo
    extra = 1

class ProductSpecificationInline(admin.TabularInline):
    model = ProductSpecification
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'brand', 'price', 'stock', 'is_featured', 'is_active')
    list_filter = ('is_featured', 'is_active', 'condition', 'category')
    search_fields = ('name', 'brand', 'model_number')
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline, ProductVideoInline, ProductSpecificationInline]


# ───────────────── REVIEW ─────────────────

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'product', 'rating', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved')
    search_fields = ('author_name', 'product__name')
    list_editable = ('is_approved',)


# ───────────────── ORDER ─────────────────

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('subtotal',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer_name', 'status', 'payment_method', 'total_amount', 'order_date')
    list_filter = ('status', 'payment_method', 'order_date')
    search_fields = ('order_number', 'customer_name', 'customer_phone')
    inlines = [OrderItemInline]


# ───────────────── CART ─────────────────

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'created_at')
    inlines = [CartItemInline]