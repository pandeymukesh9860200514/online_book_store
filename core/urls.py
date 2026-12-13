from django.urls import path
from . import views
urlpatterns = [
    path('',views.home, name="home"),
    path('search/', views.search, name="search"),
    path('book_details/<int:pk>/', views.book_details, name="book_details"),

    path('cart/', views.cart_view, name="cart_view"),
    path('cart/add/<int:book_id>/', views.add_to_card_view, name="add_to_card_view"),
    path('cart/remove/<int:item_id>/', views.remove_cart, name="remove_cart"),

    path('checkout/', views.checkout, name='checkout'),
    path('payment/verify/', views.verify_payment, name='verify_payment'),
    path('order/<int:order_id>/confirmation/', views.order_confirmation, name='order_confirmation'),

    path('admin-orders/', views.admin_orders_view, name='admin_orders'),
    
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),

]
