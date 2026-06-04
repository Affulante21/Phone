from django.shortcuts import render

from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count, Q, Avg
from django.db.models.functions import TruncDate, TruncMonth
from django.http import JsonResponse
from django.utils import timezone
from django.core.paginator import Paginator
import json
from datetime import timedelta

from .models import (
    Category, Product, ProductImage, ProductVideo,
    ProductSpecification, Review, Order, OrderItem, Cart, CartItem
)
from .forms import (
    OrderForm, ReviewForm, ProductUploadForm,
    ProductImageFormSet, ProductVideoFormSet, ProductSpecFormSet
)


# ═══════════════════════════════════════════════════════════════════════
#  PUBLIC VIEWS
# ═══════════════════════════════════════════════════════════════════════


def home(request):

    return render(request, 'home/index.html')
  
    

 



def base(request):
    featured   = Product.objects.filter(is_featured=True, is_active=True)[:8]
    categories = Category.objects.annotate(product_count=Count('products')).filter(product_count__gt=0)
    recent     = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    return render(request, 'store/base.html', {
        'featured': featured,
        'categories': categories,
        'recent': recent,
    })



def product_detail(request, slug):
    product  = get_object_or_404(Product.objects.prefetch_related(
        'images', 'videos', 'specs', 'reviews'
    ), slug=slug, is_active=True)
    reviews  = product.reviews.filter(is_approved=True)
    related  = Product.objects.filter(
        category=product.category, is_active=True
    ).exclude(id=product.id)[:4]
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

    review_form = ReviewForm()
    if request.method == 'POST':
        review_form = ReviewForm(request.POST, request.FILES)
        if review_form.is_valid():
            rev = review_form.save(commit=False)
            rev.product = product
            if request.user.is_authenticated:
                rev.user = request.user
            rev.save()
            messages.success(request, "Thanks for your review! It will appear after approval.")
            return redirect('product_detail', slug=slug)

    return render(request, 'store/product_detail.html', {
        'product':     product,
        'reviews':     reviews,
        'related':     related,
        'avg_rating':  avg_rating,
        'review_form': review_form,
    })


# ─── CART ────────────────────────────────────────────────────────────────────

"""
views.py — relevant AJAX views for cart & product deletion
Add/replace these in your existing views.py
"""

import json
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages

from .models import Product, Cart, CartItem


# ─────────────────────────────────────────────────────────
# Helper: get or create a cart for the current session/user
# ─────────────────────────────────────────────────────────
"""
views.py — drop-in replacements.
Paste into your existing views.py, replacing the old add_to_cart.

FIXES applied vs previous version:
  1. cart_count_view — was calling `models.Sum` (NameError); fixed to use the
     already-imported `Sum` from django.db.models.
  2. add_to_cart — was @require_POST so plain GET links (e.g. from other pages)
     returned 405.  Changed to @require_http_methods(['GET','POST']) so both work.
  3. _get_or_create_cart — works for both authenticated users and anonymous
     sessions; no change needed.
  4. All views handle the is_ajax flag so they respond correctly whether called
     from the product-list page (AJAX) or any other page (redirect).
"""

from django.shortcuts    import get_object_or_404, redirect
from django.http         import JsonResponse
from django.db.models    import Sum                          # ← fix: was missing
from django.views.decorators.http import require_http_methods
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages

from .models import Product, Cart, CartItem


# ────────────────────────────────────────────────────────
# Internal helper — shared by all cart views
# ────────────────────────────────────────────────────────
from django.http import JsonResponse
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_http_methods
from django.contrib import messages

def _get_or_create_cart(request):
    if not request.session.session_key:
        request.session.create()

    session_key = request.session.session_key

    cart, _ = Cart.objects.get_or_create(session_key=session_key)
    return cart


def _cart_total_qty(cart):
    return cart.cart_items.aggregate(
        total=Sum('quantity')
    )['total'] or 0


def _cart_total_qty(cart):
    """Total quantity in cart."""

    return cart.cart_items.aggregate(
        total=Sum('quantity')
    )['total'] or 0

from django.http import JsonResponse
import traceback

from django.http import JsonResponse
import traceback

from django.http import JsonResponse

def cart_count_view(request):
    """AJAX endpoint for cart badge."""

    try:
        cart = _get_or_create_cart(request)

        count = cart.cart_items.aggregate(
            total=Sum('quantity')
        )['total'] or 0

        return JsonResponse({
            "success": True,
            "count": int(count)
        })

    except Exception as e:
        print("cart_count_view error:", e)

        return JsonResponse({
            "success": False,
            "count": 0
        })


@require_http_methods(['GET', 'POST'])
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if not product.in_stock:
        return JsonResponse({
            'success': False,
            'message': 'This product is out of stock.',
        }, status=400) if is_ajax else redirect('product_list')

    cart = _get_or_create_cart(request)

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:
        item.quantity += 1
        item.save()

    count = _cart_total_qty(cart)

    if is_ajax:
        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart.',
            'cart_count': count,
            'item_quantity': item.quantity,
        })

    messages.success(request, f'{product.name} added to cart.')
    return redirect(request.META.get('HTTP_REFERER', 'product_list'))


# ────────────────────────────────────────────────────────
# POST  /products/delete/<product_id>/
# Staff only.  Ajax → JSON.  Non-Ajax → redirect.
# ────────────────────────────────────────────────────────
@require_http_methods(['POST'])
@staff_member_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    try:
        name = product.name
        product.delete()
        if is_ajax:
            return JsonResponse({'success': True, 'message': f'"{name}" has been deleted.'})
        messages.success(request, f'"{name}" has been deleted.')
    except Exception:
        if is_ajax:
            return JsonResponse(
                {'success': False, 'message': 'Failed to delete. Please try again.'},
                status=500,
            )
        messages.error(request, 'Failed to delete product.')

    return redirect('product_list')

 

 


def cart_view(request):
    cart = _get_or_create_cart(request)
    return render(request, 'store/cart.html', {'cart': cart})




def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    messages.info(request, "Item removed from cart.")
    return redirect('cart')


def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    qty  = int(request.POST.get('quantity', 1))
    if qty < 1:
        item.delete()
    else:
        item.quantity = qty
        item.save()
    return redirect('cart')


# ─── CHECKOUT / ORDER ────────────────────────────────────────────────────────

def checkout(request):
    cart = _get_or_create_cart(request)
    if not cart.cart_items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('cart')

    form = OrderForm()
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.total_amount = cart.total
            order.save()

            for ci in cart.cart_items.all():
                OrderItem.objects.create(
                    order=order,
                    product=ci.product,
                    quantity=ci.quantity,
                    price=ci.product.effective_price,
                )
                # Deduct stock
                ci.product.stock = max(0, ci.product.stock - ci.quantity)
                ci.product.save()

            cart.cart_items.all().delete()
            messages.success(request, f"Order #{order.order_number} placed successfully!")
            return redirect('order_confirmation', order_number=order.order_number)

    return render(request, 'store/checkout.html', {'form': form, 'cart': cart})


def order_confirmation(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'store/order_confirmation.html', {'order': order})


def track_order(request):
    order = None
    if request.method == 'POST':
        number = request.POST.get('order_number', '').strip()
        email  = request.POST.get('email', '').strip()
        try:
            order = Order.objects.get(order_number=number, customer_email=email)
        except Order.DoesNotExist:
            messages.error(request, "No order found with those details.")
    return render(request, 'store/track_order.html', {'order': order})


# ═══════════════════════════════════════════════════════════════════════
#  ADMIN / STAFF VIEWS
# ═══════════════════════════════════════════════════════════════════════

@staff_member_required
def admin_dashboard(request):
    now      = timezone.now()
    today    = now.date()
    week_ago = today - timedelta(days=7)
    month_ago= today - timedelta(days=30)

    # ── KPI cards ────────────────────────────────────────────────────
    total_orders   = Order.objects.count()
    today_orders   = Order.objects.filter(order_date__date=today).count()
    pending_orders = Order.objects.filter(status='pending').count()
    total_revenue  = Order.objects.filter(
        status__in=['confirmed','processing','shipped','delivered']
    ).aggregate(rev=Sum('total_amount'))['rev'] or 0
    month_revenue  = Order.objects.filter(
        status__in=['confirmed','processing','shipped','delivered'],
        order_date__date__gte=month_ago
    ).aggregate(rev=Sum('total_amount'))['rev'] or 0
    total_products = Product.objects.filter(is_active=True).count()
    low_stock      = Product.objects.filter(is_active=True, stock__lte=5).count()

    # ── Orders by status ────────────────────────────────────────────
    status_data = list(
        Order.objects.values('status')
             .annotate(count=Count('id'))
             .order_by('status')
    )

    # ── Revenue last 30 days ────────────────────────────────────────
    daily_revenue = list(
        Order.objects.filter(order_date__date__gte=month_ago)
             .annotate(day=TruncDate('order_date'))
             .values('day')
             .annotate(revenue=Sum('total_amount'), orders=Count('id'))
             .order_by('day')
    )
    for d in daily_revenue:
        d['day'] = d['day'].strftime('%Y-%m-%d')
        d['revenue'] = float(d['revenue'] or 0)

    # ── Top products ─────────────────────────────────────────────────
    top_products = list(
        OrderItem.objects.values('product__name', 'product__id')
                 .annotate(units=Sum('quantity'), revenue=Sum('price'))
                 .order_by('-units')[:10]
    )
    for p in top_products:
        p['revenue'] = float(p['revenue'] or 0)

    # ── Orders by location (city) ────────────────────────────────────
    location_data = list(
        Order.objects.values('city', 'state', 'country')
             .annotate(count=Count('id'))
             .order_by('-count')[:20]
    )

    # ── Map points: orders with lat/lng ──────────────────────────────
    map_orders = list(
        Order.objects.filter(latitude__isnull=False, longitude__isnull=False)
             .values('order_number','customer_name','city','latitude','longitude',
                     'status','total_amount','order_date')
             .order_by('-order_date')[:200]
    )
    for o in map_orders:
        o['total_amount'] = float(o['total_amount'] or 0)
        o['order_date']   = o['order_date'].strftime('%Y-%m-%d')

    # ── Recent orders ─────────────────────────────────────────────────
    recent_orders = Order.objects.select_related().prefetch_related('items').order_by('-order_date')[:10]

    # ── Category sales ────────────────────────────────────────────────
    category_sales = list(
        OrderItem.objects.values('product__category__name')
                 .annotate(units=Sum('quantity'))
                 .order_by('-units')[:8]
    )

    context = {
        'total_orders':   total_orders,
        'today_orders':   today_orders,
        'pending_orders': pending_orders,
        'total_revenue':  total_revenue,
        'month_revenue':  month_revenue,
        'total_products': total_products,
        'low_stock':      low_stock,
        'status_data':    json.dumps(status_data),
        'daily_revenue':  json.dumps(daily_revenue),
        'top_products':   json.dumps(top_products),
        'location_data':  location_data,
        'map_orders_json':json.dumps(map_orders),
        'recent_orders':  recent_orders,
        'category_sales': json.dumps(category_sales),
    }
    return render(request, 'store/admin_dashboard.html', context)


@staff_member_required
def admin_orders(request):
    orders = Order.objects.prefetch_related('items').order_by('-order_date')

    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)

    search = request.GET.get('q', '')
    if search:
        orders = orders.filter(
            Q(order_number__icontains=search) |
            Q(customer_name__icontains=search) |
            Q(customer_email__icontains=search) |
            Q(city__icontains=search)
        )

    paginator = Paginator(orders, 25)
    page      = paginator.get_page(request.GET.get('page'))

    return render(request, 'store/admin_orders.html', {
        'page_obj':      page,
        'status_choices': Order.STATUS_CHOICES,
        'selected_status': status_filter,
    })


@staff_member_required
def admin_order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f"Order status updated to {order.get_status_display()}.")
    return render(request, 'store/admin_order_detail.html', {'order': order})


from django.utils.text import slugify
import uuid

@staff_member_required   # ✅ removed duplicate decorator
def product_upload(request):
    categories = Category.objects.all()
    errors     = []

    if request.method == 'POST':
        # ── Basic fields ──────────────────────────────────────────
        name           = request.POST.get('name', '').strip()
        category_id    = request.POST.get('category')
        brand          = request.POST.get('brand', '').strip()
        description    = request.POST.get('description', '').strip()
        price          = request.POST.get('price')
        discount_price = request.POST.get('discount_price') or None
        condition      = request.POST.get('condition', 'new')
        stock          = request.POST.get('stock', 0)
        is_featured    = request.POST.get('is_featured') == 'on'

        # ── Validation ────────────────────────────────────────────
        if not name:        errors.append("Product name is required.")
        if not price:       errors.append("Price is required.")
        if not category_id: errors.append("Category is required.")

        if not errors:
            slug = slugify(name)
            if Product.objects.filter(slug=slug).exists():
                slug = f"{slug}-{uuid.uuid4().hex[:6]}"

            category = Category.objects.get(id=category_id)

            product = Product.objects.create(
                name           = name,
                slug           = slug,
                category       = category,
                brand          = brand,
                description    = description,
                price          = price,
                discount_price = discount_price,
                condition      = condition,
                stock          = stock,
                is_featured    = is_featured,
            )

            # ── Images ────────────────────────────────────────────
            for i, image_file in enumerate(request.FILES.getlist('images')):
                ProductImage.objects.create(
                    product    = product,
                    image      = image_file,
                    alt_text   = name,
                    is_primary = (i == 0),
                )

            # ── Videos ────────────────────────────────────────────
            for video_file in request.FILES.getlist('videos'):
                ProductVideo.objects.create(
                    product = product,
                    video   = video_file,
                    title   = name,
                )

            # ── Specs ─────────────────────────────────────────────
            spec_keys   = request.POST.getlist('spec_key')
            spec_values = request.POST.getlist('spec_value')
            for key, value in zip(spec_keys, spec_values):
                key, value = key.strip(), value.strip()
                if key and value:
                    ProductSpecification.objects.create(
                        product = product,
                        key     = key,
                        value   = value,
                    )

            messages.success(request, f"'{product.name}' uploaded successfully!")
            return redirect('product_detail', slug=product.slug)  # ✅ namespaced

        # ── Re-render with errors — keep categories & conditions ──
        return render(request, 'store/product_upload.html', {
            'categories': categories,
            'conditions': Product.CONDITION_CHOICES,
            'errors':     errors,
        })

    return render(request, 'store/product_upload.html', {
        'categories': categories,
        'conditions': Product.CONDITION_CHOICES,
        'errors':     errors,
    })


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related('category')

    # ── Filters ───────────────────────────────────────────────────
    category_slug = request.GET.get('category', '').strip()
    search_q      = request.GET.get('q', '').strip()
    brand         = request.GET.get('brand', '').strip()
    condition     = request.GET.get('condition', '').strip()
    min_price     = request.GET.get('min_price', '').strip()
    max_price     = request.GET.get('max_price', '').strip()
    sort          = request.GET.get('sort', 'newest')

    if category_slug:
        products = products.filter(category__slug=category_slug)
    if search_q:
        products = products.filter(
            Q(name__icontains=search_q)        |
            Q(brand__icontains=search_q)       |
            Q(description__icontains=search_q)
        )
    if brand:
        products = products.filter(brand__iexact=brand)
    if condition:
        products = products.filter(condition=condition)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    sort_map = {
        'price_asc':  'price',
        'price_desc': '-price',
        'newest':     '-created_at',
        'name':       'name',
    }
    products = products.order_by(sort_map.get(sort, '-created_at'))

    # ── Pagination ────────────────────────────────────────────────
    paginator = Paginator(products, 12)
    page_obj  = paginator.get_page(request.GET.get('page'))

    # ── Sidebar data ──────────────────────────────────────────────
    categories = Category.objects.all()                                         # ✅ all categories
    brands     = (Product.objects
                  .filter(is_active=True)
                  .values_list('brand', flat=True)
                  .distinct()
                  .order_by('brand'))                                            # ✅ sorted brands

    return render(request, 'store/product_list.html', {
        'page_obj':         page_obj,
        'categories':       categories,     # ✅
        'brands':           brands,         # ✅
        'conditions':       Product.CONDITION_CHOICES,
        # ── active filter values (so template can highlight them) ──
        'selected_category': category_slug,
        'selected_brand':    brand,
        'selected_condition':condition,
        'min_price':         min_price,
        'max_price':         max_price,
        'selected_sort':     sort,
        'search_q':          search_q,
    })


@staff_member_required
def admin_reviews(request):
    reviews = Review.objects.select_related('product').order_by('-created_at')
    if request.method == 'POST':
        review_id = request.POST.get('review_id')
        action    = request.POST.get('action')
        review    = get_object_or_404(Review, id=review_id)
        if action == 'approve':
            review.is_approved = True
            review.save()
            messages.success(request, "Review approved.")
        elif action == 'delete':
            review.delete()
            messages.info(request, "Review deleted.")
    return render(request, 'store/admin_reviews.html', {'reviews': reviews})


# ─── AJAX ────────────────────────────────────────────────────────────────────

 



from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect('signup')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        user.save()

        messages.success(request, "Account created successfully")
        return redirect('signin')

    return render(request, 'auth/signup.html')


def signin_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('product_list')  # change to your homepage
        else:
            messages.error(request, "Invalid credentials")
            return redirect('signin')

    return render(request, 'auth/signin.html')


def logout_view(request):
    logout(request)
    return redirect('signin')