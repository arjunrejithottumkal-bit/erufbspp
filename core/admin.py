from django.contrib import admin
from .models import User, DeviceCategory, Device, RefurbishmentTask, Inventory, Order, Warranty

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'email')

@admin.register(DeviceCategory)
class DeviceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('brand', 'model_name', 'category', 'base_price')
    list_filter = ('category', 'brand')
    search_fields = ('brand', 'model_name')

@admin.register(RefurbishmentTask)
class RefurbishmentTaskAdmin(admin.ModelAdmin):
    list_display = ('device', 'technician', 'stage', 'updated_at')
    list_filter = ('stage', 'technician')
    search_fields = ('device__brand', 'device__model_name')

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('task', 'grade', 'final_price', 'is_sold')
    list_filter = ('grade', 'is_sold')
    search_fields = ('task__device__brand', 'task__device__model_name')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'order_date', 'is_paid')
    list_filter = ('is_paid', 'order_date')
    search_fields = ('customer__username', 'customer__email')

@admin.register(Warranty)
class WarrantyAdmin(admin.ModelAdmin):
    list_display = ('order', 'start_date', 'end_date')
    search_fields = ('order__id',)
