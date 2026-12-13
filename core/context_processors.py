from django.db.models import Sum
from .models import CartModel


def cart_count(request):
    count = 0
    if request.user.is_authenticated:
        cart = CartModel.objects.filter(user=request.user).first()
        if cart:
            count = cart.items.aggregate(total=Sum('quantity'))['total'] or 0
    return {'cart_count': count}