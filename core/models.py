from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('TECHNICIAN', 'Technician'),
        ('CUSTOMER', 'Customer'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='CUSTOMER')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class DeviceCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Device(models.Model):
    category = models.ForeignKey(DeviceCategory, on_delete=models.CASCADE)
    brand = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100)
    specs = models.TextField()
    base_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Selling price to customers")
    buyback_base_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Base price offered to sellers for a perfect condition device")
    image = models.ImageField(upload_to='devices/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.brand} {self.model_name}"

class DeviceValuation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    condition_report = models.JSONField(help_text="Answers to condition questions")
    predicted_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_accepted = models.BooleanField(default=False)
    pickup_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, default='QUOTE_GIVEN', choices=(
        ('QUOTE_GIVEN', 'Quote Given'),
        ('ACCEPTED', 'Accepted'),
        ('PICKUP_SCHEDULED', 'Pickup Scheduled'),
        ('INSPECTING', 'Under Inspection'),
        ('PAID', 'Paid'),
        ('CANCELLED', 'Cancelled')
    ))
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Quote for {self.device} - ₹{self.predicted_price}"

class RefurbishmentTask(models.Model):
    STAGE_CHOICES = (
        ('INTAKE', 'Intake'),
        ('INSPECTION', 'Inspection'),
        ('REPAIR', 'Repairing'),
        ('READY', 'Ready for Sale'),
    )
    device = models.ForeignKey(Device, on_delete=models.CASCADE)
    technician = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'TECHNICIAN'})
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='INTAKE')
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.device} - {self.get_stage_display()}"

class Inventory(models.Model):
    GRADE_CHOICES = (
        ('A', 'Grade A - Excellent'),
        ('B', 'Grade B - Good'),
        ('C', 'Grade C - Fair'),
    )
    task = models.OneToOneField(RefurbishmentTask, on_delete=models.CASCADE)
    grade = models.CharField(max_length=1, choices=GRADE_CHOICES)
    final_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_sold = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.task.device} ({self.grade})"

class Wishlist(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wishlist')
    items = models.ManyToManyField(Inventory, blank=True)

    def __str__(self):
        return f"Wishlist for {self.user.username}"

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart for {self.user.username}"

    def get_total(self):
        return sum(item.inventory_item.final_price for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    inventory_item = models.OneToOneField(Inventory, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.inventory_item} in {self.cart}"

class Order(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'CUSTOMER'})
    inventory_item = models.ForeignKey(Inventory, on_delete=models.CASCADE)
    order_date = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    shipping_address = models.TextField()
    payment_method = models.CharField(max_length=50, default='COD')
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')


    def __str__(self):
        return f"Order {self.id} - {self.customer.username}"

class ServiceRequest(models.Model):
    REQUEST_TYPE_CHOICES = (
        ('SELL', 'Sell My Device'),
        ('REPAIR', 'Repair Request'),
    )
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('CONTACTED', 'Contacted'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    request_type = models.CharField(max_length=10, choices=REQUEST_TYPE_CHOICES)
    device_details = models.TextField(help_text="Brand, Model, Condition/Issue")
    contact_phone = models.CharField(max_length=15)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_request_type_display()} - {self.contact_phone}"


class Warranty(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField()
    terms = models.TextField()

    def __str__(self):
        return f"Warranty for {self.order.inventory_item}"
