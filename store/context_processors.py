from .models import *

def categories(request):
    return {
        'all_categories': Category.objects.all().order_by('name')
    }

 

def pending_orders_count(request):
    if request.user.is_staff:
        return {
            'pending_orders': Order.objects.filter(status='pending').count()
        }
    return {
        'pending_orders': 0
    }