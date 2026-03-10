from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
import json
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Device, DeviceCategory, Inventory, RefurbishmentTask, Cart, CartItem, Wishlist, Order, ServiceRequest, DeviceValuation

def home(request):
    # Get featured items for home page
    featured_inventory = Inventory.objects.filter(is_sold=False).select_related('task__device')[:12]
    
    context = {
        'featured_items': featured_inventory,
    }
    return render(request, 'home.html', context)

def category_view(request, category_name):
    # Try an exact match first, then fallback to icontains if needed based on the slug
    items = Inventory.objects.filter(is_sold=False, task__device__category__name__iexact=category_name).select_related('task__device')
    
    # If no items found with exact, try a loose match (e.g. 'mobiles' matching 'phone', 'tablets' matching 'tablet')
    if not items.exists():
        search_term = category_name.rstrip('s')
        if category_name.lower() == 'mobiles':
            search_term = 'phone'
        items = Inventory.objects.filter(is_sold=False, task__device__category__name__icontains=search_term).select_related('task__device')

    # Apply Filters
    grades = request.GET.getlist('grade')
    if grades:
        items = items.filter(grade__in=grades)
        
    max_price = request.GET.get('max_price')
    if max_price and max_price.isdigit():
        items = items.filter(final_price__lte=max_price)
        
    sort_by = request.GET.get('sort')
    if sort_by == 'price_asc':
        items = items.order_by('final_price')
    elif sort_by == 'price_desc':
        items = items.order_by('-final_price')
    elif sort_by == 'newest':
        items = items.order_by('-id')

    category_display_name = category_name.replace('-', ' ').title()
    return render(request, 'category.html', {
        'items': items, 
        'category_name': category_display_name,
        'selected_grades': grades,
        'current_max_price': max_price or '200000',
        'current_sort': sort_by or ''
    })


@login_required
def technician_dashboard(request):
    if request.user.role != 'TECHNICIAN' and request.user.role != 'ADMIN':
        messages.error(request, "Access denied. Technician permissions required.")
        return redirect('home')
        
    tasks = RefurbishmentTask.objects.filter(technician=request.user).exclude(stage='READY').select_related('device')
    
    return render(request, 'technician_dashboard.html', {
        'tasks': tasks,
        'stage_choices': RefurbishmentTask.STAGE_CHOICES
    })

@login_required
def update_task_stage(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(RefurbishmentTask, id=task_id, technician=request.user)
        new_stage = request.POST.get('stage')
        if new_stage in dict(RefurbishmentTask.STAGE_CHOICES):
            task.stage = new_stage
            task.save()
            messages.success(request, f"Task for {task.device} updated to {task.get_stage_display()}.")
    return redirect('technician_dashboard')

from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email')

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.role = 'CUSTOMER' # Default role
            user.save()
            login(request, user)
            messages.success(request, f"Account created! Welcome, {user.username}!")
            return redirect('home')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            if user.role == 'ADMIN':
                return redirect('/admin/')
            elif user.role == 'TECHNICIAN':
                return redirect('technician_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('home')
    
def product_detail(request, pk):
    inventory = get_object_or_404(Inventory, pk=pk, is_sold=False)
    in_wishlist = False
    in_cart = False
    if request.user.is_authenticated:
        if hasattr(request.user, 'wishlist'):
            in_wishlist = request.user.wishlist.items.filter(id=inventory.id).exists()
        if hasattr(request.user, 'cart'):
            in_cart = request.user.cart.items.filter(inventory_item=inventory).exists()
            
    return render(request, 'product_detail.html', {
        'inventory': inventory,
        'in_wishlist': in_wishlist,
        'in_cart': in_cart
    })

# --- Wishlist Views ---
@login_required
def toggle_wishlist(request, item_id):
    item = get_object_or_404(Inventory, id=item_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    
    if item in wishlist.items.all():
        wishlist.items.remove(item)
        messages.info(request, "Item removed from wishlist.")
    else:
        wishlist.items.add(item)
        messages.success(request, "Item added to wishlist!")
        
    return redirect(request.META.get('HTTP_REFERER', 'home'))

@login_required
def wishlist_view(request):
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    items = wishlist.items.filter(is_sold=False)
    return render(request, 'wishlist.html', {'items': items})


# --- Cart Views ---
@login_required
def add_to_cart(request, item_id):
    inventory_item = get_object_or_404(Inventory, id=item_id, is_sold=False)
    cart, created = Cart.objects.get_or_create(user=request.user)
    
    # Check if already in cart
    if CartItem.objects.filter(cart=cart, inventory_item=inventory_item).exists():
        messages.info(request, "This item is already in your cart.")
    else:
        CartItem.objects.create(cart=cart, inventory_item=inventory_item)
        messages.success(request, f"{inventory_item.task.device.model_name} added to cart!")
        
    return redirect('cart_view')

@login_required
def remove_from_cart(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    cart_item = get_object_or_404(CartItem, cart=cart, inventory_item__id=item_id)
    cart_item.delete()
    messages.info(request, "Item removed from cart.")
    return redirect('cart_view')

@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.select_related('inventory_item__task__device')
    total = cart.get_total()
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

# --- Checkout ---
@login_required
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = cart.items.all()
    
    if not cart_items:
        messages.error(request, "Your cart is empty.")
        return redirect('cart_view')
        
    if request.method == 'POST':
        address = request.POST.get('address', 'Test Address')
        payment_method = request.POST.get('payment_method', 'COD')
        
        for item in cart_items:
            # Mark as sold
            item.inventory_item.is_sold = True
            item.inventory_item.save()
            
            # Create Order
            Order.objects.create(
                customer=request.user,
                inventory_item=item.inventory_item,
                is_paid=True, # Simulated payment
                shipping_address=address,
                payment_method=payment_method
            )
            
        cart.items.all().delete()
        messages.success(request, "Order placed successfully! Thank you for shopping with Refurb Store.")
        return redirect('home')
        
    total = cart.get_total()
    return render(request, 'checkout.html', {'cart_items': cart_items, 'total': total})

@login_required
def profile_view(request):
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.phone_number = request.POST.get('phone_number')
        request.user.address = request.POST.get('address')
        request.user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('profile_view')
    return render(request, 'profile.html')

@login_required
def orders_view(request):
    orders = Order.objects.filter(customer=request.user).select_related('inventory_item__task__device').order_by('-order_date')
    return render(request, 'orders.html', {'orders': orders})

from .utils import render_to_pdf
from django.utils import timezone

@login_required
def download_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    context = {
        'order': order,
        'today': timezone.now(),
        'company_name': 'Refurb Store',
    }
    pdf = render_to_pdf('pdf/invoice.html', context)
    if pdf:
        response = HttpResponse(pdf.content, content_type='application/pdf')
        filename = f"Invoice_{order.id}.pdf"
        content = f"inline; filename={filename}"
        response['Content-Disposition'] = content
        return response
    return HttpResponse("Error generating PDF", status=400)

@login_required
def download_warranty(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer=request.user)
    context = {
        'order': order,
        'today': timezone.now(),
        'expiry_date': order.order_date + timezone.timedelta(days=180), # 6 months
        'company_name': 'Refurb Store',
    }
    pdf = render_to_pdf('pdf/warranty.html', context)
    if pdf:
        response = HttpResponse(pdf.content, content_type='application/pdf')
        filename = f"Warranty_{order.id}.pdf"
        content = f"inline; filename={filename}"
        response['Content-Disposition'] = content
        return response
    return HttpResponse("Error generating PDF", status=400)

@login_required
def admin_orders_view(request):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied. Admin permissions required.")
        return redirect('home')
    
    orders = Order.objects.select_related('customer', 'inventory_item__task__device').order_by('-order_date')
    return render(request, 'admin_orders.html', {'orders': orders})

@login_required
def update_order_status(request, order_id):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f"Order #{order.id} status updated to {order.get_status_display()}.")
    
    return redirect('admin_orders_view')

def smart_valuation(request):
    if request.method == 'POST':
        device_id = request.POST.get('device_id')
        device = get_object_or_404(Device, id=device_id)
        
        base_price = float(device.buyback_base_price)
        deductions = 0
        condition_report = {}
        questions = [
            ('screen_cracked', 'Screen Cracked', 0.25),
            ('body_dents', 'Body Dents/Scratches', 0.15),
            ('camera_faulty', 'Camera Faulty', 0.20),
            ('battery_poor', 'Battery Service Needed', 0.10),
        ]
        for key, label, factor in questions:
            is_defective = request.POST.get(key) == 'yes'
            condition_report[label] = 'Yes' if is_defective else 'No'
            if is_defective:
                deductions += base_price * factor
        
        predicted_price = max(base_price - deductions, base_price * 0.1)
        valuation = DeviceValuation.objects.create(
            user=request.user if request.user.is_authenticated else None,
            device=device,
            condition_report=condition_report,
            predicted_price=predicted_price
        )
        return render(request, 'sell_quote.html', {'valuation': valuation})

    # Group devices by category and then brand for card display
    sellable_categories = ['Smartphones', 'Laptops']
    grouped = {}
    for cat_name in sellable_categories:
        devices = Device.objects.filter(
            category__name=cat_name,
            buyback_base_price__isnull=False
        ).order_by('brand', 'model_name')
        if devices.exists():
            brand_groups = {}
            for d in devices:
                brand_groups.setdefault(d.brand, []).append(d)
            grouped[cat_name] = brand_groups

    return render(request, 'sell_valuation_wiz.html', {'grouped': grouped})

@login_required
def confirm_valuation(request, valuation_id):
    valuation = get_object_or_404(DeviceValuation, id=valuation_id, user=request.user)
    
    if request.method == 'POST':
        pickup_date = request.POST.get('pickup_date')
        valuation.pickup_date = pickup_date
        valuation.is_accepted = True
        valuation.status = 'PICKUP_SCHEDULED'
        valuation.save()
        
        messages.success(request, f"Pickup scheduled for {valuation.device}! Our executive will contact you.")
        return redirect('orders_view') # Or a new 'My Repairs/Sells' page
        
    return redirect('smart_valuation')

def request_repair(request):
    if request.method == 'POST':
        device_details = request.POST.get('device_details')
        contact_phone = request.POST.get('contact_phone')
        
        ServiceRequest.objects.create(
            user=request.user if request.user.is_authenticated else None,
            request_type='REPAIR',
            device_details=device_details,
            contact_phone=contact_phone
        )
        messages.success(request, "Your repair request has been submitted! We will contact you soon.")
        return redirect('home')
    return render(request, 'request_repair.html')

@login_required
def manage_service_requests(request):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    
    requests = ServiceRequest.objects.all().order_by('-created_at')
    return render(request, 'manage_services.html', {'service_requests': requests})

@login_required
def update_service_status(request, request_id):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    
    if request.method == 'POST':
        service_req = get_object_or_404(ServiceRequest, id=request_id)
        new_status = request.POST.get('status')
        if new_status in dict(ServiceRequest.STATUS_CHOICES):
            service_req.status = new_status
            service_req.save()
            messages.success(request, f"Request #{service_req.id} updated to {service_req.get_status_display()}.")
    
    return redirect('manage_service_requests')

@login_required
def my_valuations(request):
    valuations = DeviceValuation.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_valuations.html', {'valuations': valuations})

@login_required
def admin_dashboard(request):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
        
    # Aggregate data for dashboard cards
    data = {
        'pending_orders': Order.objects.filter(status='PENDING').count(),
        'total_orders': Order.objects.count(),
        'pending_repairs': ServiceRequest.objects.filter(request_type='REPAIR', status='PENDING').count(),
        'pending_sells': DeviceValuation.objects.filter(status='ACCEPTED').count(), # Accepted quotes waiting for pickup
        'total_devices': Device.objects.count(),
        'recent_orders': Order.objects.order_by('-order_date')[:5],
        'recent_services': ServiceRequest.objects.order_by('-created_at')[:5]
    }
    return render(request, 'admin_dashboard.html', data)

@login_required
def admin_devices(request):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    devices = Device.objects.all().select_related('category').order_by('category__name', 'brand', 'model_name')
    categories = DeviceCategory.objects.all()
    return render(request, 'admin_devices.html', {'devices': devices, 'categories': categories})

@login_required
def add_device(request):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    categories = DeviceCategory.objects.all()
    if request.method == 'POST':
        category_id = request.POST.get('category')
        category = get_object_or_404(DeviceCategory, id=category_id)
        
        # Create the Device
        device = Device.objects.create(
            category=category,
            brand=request.POST.get('brand'),
            model_name=request.POST.get('model_name'),
            specs=request.POST.get('specs', ''),
            base_price=request.POST.get('base_price'),
            buyback_base_price=request.POST.get('buyback_base_price') or None,
        )
        
        # Check if Admin wants to add initial stock
        stock_grade = request.POST.get('stock_grade')
        stock_price = request.POST.get('stock_price')
        
        if stock_grade and stock_price:
            # Create a Task pre-completed
            task = RefurbishmentTask.objects.create(
                device=device,
                technician=request.user,
                stage='READY',
                notes='Initial stock added via Admin.'
            )
            # Create Inventory
            Inventory.objects.create(
                task=task,
                grade=stock_grade,
                final_price=stock_price,
                is_sold=False
            )
            messages.success(request, f"Device added successfully! Also added 1 '{stock_grade}' grade item to inventory.")
        else:
            messages.success(request, "Device added successfully!")
            
        return redirect('admin_devices')
    return render(request, 'add_edit_device.html', {'categories': categories, 'device': None})

@login_required
def edit_device(request, device_id):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    device = get_object_or_404(Device, id=device_id)
    categories = DeviceCategory.objects.all()
    if request.method == 'POST':
        device.category = get_object_or_404(DeviceCategory, id=request.POST.get('category'))
        device.brand = request.POST.get('brand')
        device.model_name = request.POST.get('model_name')
        device.specs = request.POST.get('specs', '')
        device.base_price = request.POST.get('base_price')
        buyback = request.POST.get('buyback_base_price')
        device.buyback_base_price = buyback if buyback else None
        device.save()
        messages.success(request, f"{device} updated successfully!")
        return redirect('admin_devices')
    return render(request, 'add_edit_device.html', {'categories': categories, 'device': device})

@login_required
def delete_device(request, device_id):
    if request.user.role != 'ADMIN':
        messages.error(request, "Access denied.")
        return redirect('home')
    device = get_object_or_404(Device, id=device_id)
    if request.method == 'POST':
        device.delete()
        messages.success(request, "Device deleted.")
    return redirect('admin_devices')



def search_view(request):
    query = request.GET.get('q', '')
    # Get unsold items
    items = Inventory.objects.filter(is_sold=False).select_related('task__device')
    
    if query:
        items = items.filter(
            Q(task__device__model_name__icontains=query) |
            Q(task__device__brand__icontains=query) |
            Q(task__device__category__name__icontains=query)
        )
    
    return render(request, 'category.html', {
        'items': items,
        'category_name': f"Search Results: {query}" if query else "All Products",
        'query': query
    })

def chatbot_response(request):
    """
    Handle AI chatbot responses for help assistance and device search.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').lower()
            
            # Simple keyword matching for help assistance
            if 'order' in user_message and ('track' in user_message or 'status' in user_message):
                response = "You can track your order status in the 'My Orders' section of your account profile. If it's already shipped, you'll see a tracking link there!"
            elif 'warranty' in user_message or 'guarantee' in user_message:
                response = "Every REFURB STORE Assured device comes with a 6-month comprehensive warranty. You can download your warranty card directly from your Order History page."
            elif 'sell' in user_message:
                response = "Selling is easy! Go to the 'Sell' page, pick your device, and calculate your price. We offer free doorstep pickup and instant payment."
            elif 'specs' in user_message or 'details' in user_message or 'specification' in user_message or 'about' in user_message:
                # Device search logic
                # Clean up query
                clean_query = user_message
                for word in ['specs', 'specifications', 'details', 'about', 'tell', 'me', 'show', 'of']:
                    clean_query = clean_query.replace(word, '')
                clean_query = clean_query.replace('?', '').strip()
                
                if clean_query:
                    device = Device.objects.filter(Q(model_name__icontains=clean_query) | Q(brand__icontains=clean_query)).first()
                    if device:
                        response = f"**{device.brand} {device.model_name} Specifications:**\n\n{device.specs}\n\nBase Price: ₹{device.base_price}"
                    else:
                        response = f"I couldn't find specific details for '{clean_query}'. Try searching for a model name like 'iPhone 15' or 'MacBook Pro'."
                else:
                    response = "Sure! Which device would you like to know more about? You can ask something like 'Show me iPhone 14 specs'."
            elif 'hi' in user_message or 'hello' in user_message or 'hey' in user_message:
                response = "Hello! I'm your Refurb Store Assistant. How can I help you today? You can ask about orders, warranty, or device specifications!"
            else:
                response = "I'm not quite sure I understand. You can ask me about tracking orders, warranty info, selling a device, or search for device specifications (e.g., 'iPhone 15 specs')."
                
            return JsonResponse({'message': response})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid request'}, status=405)
