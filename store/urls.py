from django.urls import path
from . import views


from django.urls import path
from .views import signup_view, signin_view, logout_view
 

urlpatterns = [
    path('products/delete/<int:product_id>/', views.delete_product,name='delete_product'),
        
         
 
    # ─── Cart ───────────────────────────────────────────
    # Add to cart — supports both AJAX (POST + X-Requested-With header)
    # and plain GET/POST fallback
    path('cart/add/<int:product_id>/',  views.add_to_cart,     name='add_to_cart'),
 
    # Cart count — lightweight JSON endpoint for badge updates
    
    path('cart/count/',  views.cart_count_view, name='cart_count'),
 
    # Main cart page
 
    # AUTH Start 

    path('signup/', signup_view, name='signup'),
    path('signin/', signin_view, name='signin'),
    path('logout/', logout_view, name='logout'),

    # AUTH Ends
    # ─── Public ──────────────────────────────────────────────────────────
    
    path('',                              views.home,               name='home'),
    path('base',                              views.base,               name='base'),

    path('products/',                     views.product_list,       name='product_list'),
    path('products/<slug:slug>/',         views.product_detail,     name='product_detail'),

    # ─── Cart ─────────────────────────────────────────────────────────────
    path('cart/',                         views.cart_view,          name='cart'),
    path('cart/add/<int:product_id>/',    views.add_to_cart,        name='add_to_cart'),
    path('cart/remove/<int:item_id>/',    views.remove_from_cart,   name='remove_from_cart'),
    path('cart/update/<int:item_id>/',    views.update_cart,        name='update_cart'),


    # ─── Checkout & Orders ────────────────────────────────────────────────
    path('checkout/',                     views.checkout,           name='checkout'),
    path('order/<str:order_number>/confirmation/',
                                          views.order_confirmation, name='order_confirmation'),
    path('track-order/',                  views.track_order,        name='track_order'),

    # ─── Admin / Staff ────────────────────────────────────────────────────
    path('staff/dashboard/',              views.admin_dashboard,    name='admin_dashboard'),
    path('staff/orders/',                 views.admin_orders,       name='admin_orders'),
    path('staff/orders/<str:order_number>/',
                                          views.admin_order_detail, name='admin_order_detail'),
    path('staff/products/upload/',        views.product_upload,     name='product_upload'),
    path('staff/reviews/',                views.admin_reviews,      name='admin_reviews'),
]