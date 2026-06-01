from PIL import Image
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q
from django.shortcuts import render, redirect
from .models import Producer, Product, Manufacturer, Category, Type, Status, CustomUser, Order, ProductOrder, Address

def login_(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.is_superuser:
                messages.info(request, f'У вас есть права администратора, {request.user.fio}')
            elif user.is_staff:
                messages.info(request, f'У вас есть права менеджера, {request.user.fio}')
            else:
                messages.success(request, f'Вы успешно вошли {request.user.fio}!')
            return redirect('home')
        else:
            return redirect('login')
    return render(request, 'login.html')

def logout_(request):
    logout(request)
    messages.success(request, 'Вы успешно вышли!')
    return redirect('login')

def filter(request):
    products = Product.objects.all()
    search = request.GET.get('search', '')
    filter = request.GET.get('filter', '')
    sort = request.GET.get('sort', '')
    if search:
        products = products.filter(Q(description__icontains=search) |
                                   Q(type__name__icontains=search))
    if filter:
        products = products.filter(producer=filter)
    if sort == 'sort_asc':
        products = products.order_by('amount')
    elif sort == 'sort_desc':
        products = products.order_by('-amount')
    context = {
        'products': products,
        'producers': Producer.objects.all(),
        'search': search,
        'filter': filter,
        'sort': sort,
        'productorders': ProductOrder.objects.all(),
        'manufacturers': Manufacturer.objects.all(),
        'categories': Category.objects.all(),
        'statuses': Status.objects.all(),
    }
    return context

def home(request):
    context = filter(request)
    return render(request, 'home.html', context)

def order(request):
    context = filter(request)
    return render(request, 'order.html', context)

def add(request):
    if request.method == 'POST':
        image = request.FILES.get('image')
        if image:
            img = Image.open(image)
            if img.width > 600 or img.height > 600:
                messages.error(request, 'Изображение больше чем 300х200 пикселей!')
                return redirect('home')
        producer, created = Producer.objects.get_or_create(name=request.POST.get('producer', ''))
        type_name = request.POST.get('type', '')
        type, created = Type.objects.get_or_create(name=type_name)
        Product.objects.create(
            article=request.POST.get('article'),
            unit=request.POST.get('unit'),
            amount=request.POST.get('amount'),
            discount=request.POST.get('discount'),
            image=image,
            price=request.POST.get('price'),
            description=request.POST.get('description'),
            category=Category.objects.get(id=request.POST.get('category')),
            manufacturer=Manufacturer.objects.get(id=request.POST.get('manufacturer')),
            producer=producer,
            type=type,
        )
        messages.success(request, 'Товар успешно добавлен!')
    return redirect('home')

def edit(request, id):
    if request.method == 'POST':
        product = Product.objects.get(id=id)
        image = request.FILES.get('image')
        if image:
            with Image.open(image) as img:
                if img.width > 600 or img.height > 600:
                    messages.error(request, 'Изображение больше чем 300х200 пикселей!')
                    return redirect('home')
            product.image.delete()
            product.image = image
        type, created = Type.objects.get_or_create(name=request.POST.get('type', ''))
        producer, created = Producer.objects.get_or_create(name=request.POST.get('producer', ''))
        category = request.POST.get('category')
        manufacturer = request.POST.get('manufacturer')
        product.article=request.POST.get('article')
        product.price=request.POST.get('price')
        product.category=Category.objects.get(id=category)
        product.manufacturer=Manufacturer.objects.get(id=manufacturer)
        product.producer=producer
        product.type=type
        product.amount=request.POST.get('amount')
        product.unit=request.POST.get('unit')
        product.discount=request.POST.get('discount')
        product.description=request.POST.get('description')
        product.save()
        messages.success(request, 'Товар успешно обновлен!')
    return redirect('home')

def add_order(request):
    if request.method == 'POST':
        status = request.POST.get('status')
        product = request.POST.get('product')
        address, created = Address.objects.get_or_create(name=request.POST.get('address', ''))
        order = Order.objects.create(
            date_order=request.POST.get('date_order'),
            date_deliver=request.POST.get('date_deliver'),
            address=address,
            status=Status.objects.get(id=status),
        )
        ProductOrder.objects.create(
            product=Product.objects.get(id=product),
            order=order,
        )
        messages.success(request, 'Заказ успешно добавлен!')
    return redirect('order')

def edit_order(request, id):
    if request.method == 'POST':
        product_order =ProductOrder.objects.get(id=id)
        order = product_order.order
        status = request.POST.get('status')
        order.status = Status.objects.get(id=status)
        address, created = Address.objects.get_or_create(name=request.POST.get('address', ''))
        order.address = address
        order.date_order = request.POST.get('date_order')
        order.date_deliver = request.POST.get('date_deliver')
        order.save()
        product = request.POST.get('product')
        product_order.product = Product.objects.get(id=product)
        product_order.save()
        messages.success(request, 'Заказ успешно обновлен!')
    return redirect('order')

def delete(request, id):
    product = Product.objects.get(id=id)
    if ProductOrder.objects.filter(product=product):
        messages.error(request, 'Товар находиться в заказе!')
        return redirect('home')
    else:
        product.delete()
    return redirect('home')

def delete_order(request, id):
    order = Order.objects.get(id=id)
    order.delete()
    messages.success(request, 'Заказ успешно удален!')
    return redirect('order')