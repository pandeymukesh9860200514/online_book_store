from django.shortcuts import render, get_object_or_404, redirect
from .models import BooksModel, CategoryModel, CartModel, CartItemsModel, OrderModel, OrderItemsModel, PaymentModel
from django.db.models import Q
from django.contrib.auth.models import User
from .forms import RegisterForm
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .services import khalti_initiate_payment, create_order_from_cart, confirm_payment


def custom_404(request, exception):
    return render(request, "core/404.html", status=404)

def home(request):
    books = BooksModel.objects.all()
    category_id = request.GET.get('category')
    first_name = request.user.first_name if request.user.is_authenticated else " Guest." # used in home for welcome client
    if category_id:
        books = books.filter(category__id=category_id).distinct() # It ensures duplicate results are removed.

    context = {
        'books': books,
        'categories': CategoryModel.objects.all(),
        'first_name': first_name,
    }
    return render(request, 'core/home.html', context)


def search(request):
    query = request.GET.get('q', '').strip()
    books = []
    # books = BooksModel.objects.none()

    if query:
        books = (
            BooksModel.objects.filter(
                # | (or) = we need to add Q before use |
                Q(author__icontains=query) |
                Q(title__icontains=query) |
                Q(description__icontains=query)
            )
        ).distinct() # .distinct() = makes sure duplicate database results aren't returned.

    context = {
        'books': books,
        'query': query,
        'categories': CategoryModel.objects.all(),
    }
    return render(request, 'core/search_results.html', context)


def book_details(request,pk):
    books = get_object_or_404(BooksModel,pk=pk)
    context = {
        'books':books,
        'categories':CategoryModel.objects.all()
    }
    return render(request, "core/book_details.html", context)

# add-cart
@login_required
def add_to_card_view(request, book_id):
    book = get_object_or_404(BooksModel, id=book_id) # get the book
    cart, created = CartModel.objects.get_or_create(user=request.user)

    cart_item, created = CartItemsModel.objects.get_or_create(
        cart=cart,
        book=book
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f'"{book.title}" has been added to your cart.')
    return redirect("book_details", pk=book_id)

# Display the cartx 
@login_required
def cart_view(request):
    cart,_ = CartModel.objects.get_or_create(user=request.user)
    return render(request, "core/cart.html",{'cart':cart})

@login_required
def remove_cart(request, item_id):
    
    item = get_object_or_404(CartItemsModel, id=item_id, cart__user=request.user)

    if item.quantity > 1:
        item.quantity -= 1
        item.save()
        messages.success(request, f'"One copy of {item.book}" has been remove from your cart.')
    else:
        item.delete()
        messages.success(request, f'"{item.book}" has been remove from your cart.')
    return redirect("cart_view")


@login_required
def checkout(request):
    order = create_order_from_cart(request.user)

    if order is None:
        messages.info(request, "Your cart is empty.")
        return redirect("cart_view")

    status_code, data = khalti_initiate_payment(
        order=order,
        return_url=request.build_absolute_uri("/payment/verify/"),
        website_url=request.build_absolute_uri("/"),
        customer_name=request.user.get_full_name() or request.user.username,
        customer_email=request.user.email or "test@example.com",
    )

    if status_code == 200:
        return redirect(data["payment_url"])

    order.delete()
    return render(request, "core/checkout_failed.html", {"error": data})


def verify_payment(request):
    pidx = request.GET.get("pidx")
    purchase_order_id = request.GET.get("purchase_order_id")

    order, error = confirm_payment(pidx, purchase_order_id, request.user)

    if order:
        messages.success(request, "Payment successful! Your order is confirmed.")
        return redirect("order_confirmation", order_id=order.id)

    messages.error(request, error or "Payment could not be verified.")
    return redirect("cart_view")


@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(OrderModel, id=order_id, user=request.user)
    return render(request, "core/order_confirmation.html", {"order": order})


from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def admin_orders_view(request):
    orders = OrderModel.objects.select_related('user', 'paymentmodel').order_by('-order_date')
    return render(request, 'core/admin_orders.html', {'orders': orders})

def register_view(requst):
    if requst.method == "POST":
        form = RegisterForm(data=requst.POST)

        if form.is_valid():
            print(form.cleaned_data)
            data = form.cleaned_data

            # create_user = uses hasing and salting to store password in DB
            User.objects.create_user(
                username=data.get('username'),
                first_name=data.get('first_name'),
                last_name=data.get('last_name'),
                email=data.get('email'),
                password=data.get('password'),
            )
            return redirect('login')
        else:
            return render(requst, "core/register.html",{'form':form})
    else:
        form = RegisterForm()
    return render(requst,"core/register.html",{'form':form})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        print(username,password)

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            print('login successful')
            return redirect('home')
    return render(request,"core/login.html")

def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')
            


