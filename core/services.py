import requests
from django.conf import settings
from .models import CartModel, OrderModel, OrderItemsModel, PaymentModel


def khalti_initiate_payment(order, return_url, website_url, customer_name, customer_email):
    """Ask Khalti to start a payment. Returns (status_code, response_json)."""
    payload = {
        "return_url": return_url,
        "website_url": website_url,
        "amount": int(order.total_amount * 100),  # Khalti wants paisa
        "purchase_order_id": str(order.id),
        "purchase_order_name": f"Order #{order.id}",
        "customer_info": {
            "name": customer_name,
            "email": customer_email,
        },
    }
    headers = {"Authorization": f"Key {settings.KHALTI_SECRET_KEY}"}

    response = requests.post(
        f"{settings.KHALTI_BASE_URL}/epayment/initiate/",
        json=payload,
        headers=headers,
    )
    return response.status_code, response.json()


def khalti_lookup_payment(pidx):
    """Ask Khalti for the real status of a payment."""
    headers = {"Authorization": f"Key {settings.KHALTI_SECRET_KEY}"}
    response = requests.post(
        f"{settings.KHALTI_BASE_URL}/epayment/lookup/",
        json={"pidx": pidx},
        headers=headers,
    )
    return response.json()


def create_order_from_cart(user):
    """Build an Order + OrderItems from the user's cart. Returns None if cart is empty."""
    cart, _ = CartModel.objects.get_or_create(user=user)
    items = cart.items.all()

    if not items:
        return None

    order = OrderModel.objects.create(user=user, total_amount=cart.total)
    for item in items:
        OrderItemsModel.objects.create(
            order=order,
            book=item.book,
            quantity=item.quantity,
            price=item.book.price,
        )
    return order


def confirm_payment(pidx, purchase_order_id, user):
    """
    Verify with Khalti and confirm the order if payment really went through.
    Returns (order, error_message) — one of the two is always None.
    """
    if not pidx or not purchase_order_id:
        return None, "Missing payment reference."

    data = khalti_lookup_payment(pidx)

    if data.get("status") != "Completed":
        return None, "Payment was not completed."

    order = OrderModel.objects.filter(id=purchase_order_id, user=user).first()
    if not order:
        return None, "Order not found."

    PaymentModel.objects.get_or_create(
        order=order,
        defaults={"pidx": pidx, "amount": order.total_amount, "status": "Completed"},
    )
    order.status = "confirmed"
    order.save()

    cart = CartModel.objects.filter(user=user).first()
    if cart:
        cart.items.all().delete()

    return order, None