from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_view, name='search'),
    path('category/<str:category_name>/', views.category_view, name='category'),
    path('technician/', views.technician_dashboard, name='technician_dashboard'),
    path('technician/update/<int:task_id>/', views.update_task_stage, name='update_task_stage'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    
    # Store actions
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:item_id>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('account/profile/', views.profile_view, name='profile_view'),
    path('account/orders/', views.orders_view, name='orders_view'),
    path('order/<int:order_id>/invoice/', views.download_invoice, name='download_invoice'),
    path('order/<int:order_id>/warranty/', views.download_warranty, name='download_warranty'),
    path('sell/', views.smart_valuation, name='sell_device'),
    path('sell/confirm/<int:valuation_id>/', views.confirm_valuation, name='confirm_valuation'),
    # Admin routes
    path('management/', views.admin_dashboard, name='admin_dashboard'),
    path('management/orders/', views.admin_orders_view, name='admin_orders_view'),
    path('management/orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('management/services/', views.manage_service_requests, name='manage_service_requests'),
    path('management/services/update/<int:request_id>/', views.update_service_status, name='update_service_status'),
    path('management/devices/', views.admin_devices, name='admin_devices'),
    path('management/devices/add/', views.add_device, name='add_device'),
    path('management/devices/edit/<int:device_id>/', views.edit_device, name='edit_device'),
    path('management/devices/delete/<int:device_id>/', views.delete_device, name='delete_device'),
    path('account/sell-requests/', views.my_valuations, name='my_valuations'),
    path('chatbot/', views.chatbot_response, name='chatbot_response'),
]
