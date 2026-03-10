import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'refurb_store.settings')
django.setup()

from core.models import Device, DeviceCategory, Inventory, RefurbishmentTask
import random

def populate():
    # 1. Create Categories
    phone_cat, _ = DeviceCategory.objects.get_or_create(name='Smartphones', description='Refurbished mobile phones')
    laptop_cat, _ = DeviceCategory.objects.get_or_create(name='Laptops', description='Refurbished laptops and ultrabooks')
    tablet_cat, _ = DeviceCategory.objects.get_or_create(name='Tablets', description='Refurbished tablets')
    watch_cat, _ = DeviceCategory.objects.get_or_create(name='Smartwatches', description='Refurbished smartwatches')
    audio_cat, _ = DeviceCategory.objects.get_or_create(name='Audio', description='Refurbished headphones and speakers')
    gaming_cat, _ = DeviceCategory.objects.get_or_create(name='Gaming', description='Refurbished gaming consoles')
    tv_cat, _ = DeviceCategory.objects.get_or_create(name='TVs', description='Refurbished Smart TVs')

    # 2. Define Devices (INR Pricing)
    devices = [
        # Smartphones
        {'category': phone_cat, 'brand': 'Apple', 'model_name': 'iPhone 14 Pro', 'specs': '128GB, Deep Purple, Unlocked', 'base_price': 84999.00, 'image': 'devices/phone_placeholder.jpg'},
        {'category': phone_cat, 'brand': 'Apple', 'model_name': 'iPhone 13', 'specs': '256GB, Midnight, Unlocked', 'base_price': 52999.00, 'image': 'devices/phone_placeholder.jpg'},
        {'category': phone_cat, 'brand': 'Samsung', 'model_name': 'Galaxy S23 Ultra', 'specs': '256GB, Phantom Black', 'base_price': 92999.00, 'image': 'devices/phone_placeholder.jpg'},
        {'category': phone_cat, 'brand': 'Google', 'model_name': 'Pixel 7 Pro', 'specs': '128GB, Hazel, Unlocked', 'base_price': 64999.00, 'image': 'devices/phone_placeholder.jpg'},
        
        # Laptops
        {'category': laptop_cat, 'brand': 'Apple', 'model_name': 'MacBook Pro 14" (M2 Pro)', 'specs': '16GB RAM, 512GB SSD, Space Gray', 'base_price': 149999.00, 'image': 'devices/laptop_placeholder.jpg'},
        {'category': laptop_cat, 'brand': 'Dell', 'model_name': 'XPS 13', 'specs': 'Core i7 12th Gen, 16GB RAM, 512GB SSD', 'base_price': 89999.00, 'image': 'devices/laptop_placeholder.jpg'},
        {'category': laptop_cat, 'brand': 'Lenovo', 'model_name': 'ThinkPad X1 Carbon', 'specs': 'Core i7, 16GB RAM, 1TB SSD', 'base_price': 99999.00, 'image': 'devices/laptop_placeholder.jpg'},
        
        # Tablets
        {'category': tablet_cat, 'brand': 'Apple', 'model_name': 'iPad Air (5th Gen)', 'specs': '64GB, Wi-Fi, Blue', 'base_price': 42999.00, 'image': 'devices/tablet_placeholder.jpg'},
        {'category': tablet_cat, 'brand': 'Samsung', 'model_name': 'Galaxy Tab S8', 'specs': '128GB, Wi-Fi, Graphite', 'base_price': 46999.00, 'image': 'devices/tablet_placeholder.jpg'},
        
        # Smartwatches
        {'category': watch_cat, 'brand': 'Apple', 'model_name': 'Apple Watch Series 8', 'specs': '45mm, GPS + Cellular, Midnight Aluminum', 'base_price': 29999.00, 'image': 'devices/watch_placeholder.jpg'},
        {'category': watch_cat, 'brand': 'Samsung', 'model_name': 'Galaxy Watch 5 Pro', 'specs': '45mm, Bluetooth, Black Titanium', 'base_price': 24999.00, 'image': 'devices/watch_placeholder.jpg'},
        
        # Audio
        {'category': audio_cat, 'brand': 'Sony', 'model_name': 'WH-1000XM5', 'specs': 'Wireless Noise Canceling Headphones, Black', 'base_price': 26999.00, 'image': 'devices/audio_placeholder.jpg'},
        {'category': audio_cat, 'brand': 'Apple', 'model_name': 'AirPods Pro (2nd Gen)', 'specs': 'Wireless Earbuds with MagSafe Case', 'base_price': 18999.00, 'image': 'devices/audio_placeholder.jpg'},
        {'category': audio_cat, 'brand': 'JBL', 'model_name': 'Charge 5', 'specs': 'Portable Bluetooth Speaker, Blue', 'base_price': 10999.00, 'image': 'devices/audio_placeholder.jpg'},
        
        # Gaming
        {'category': gaming_cat, 'brand': 'Sony', 'model_name': 'PlayStation 5', 'specs': 'Disc Edition, 825GB SSD, White', 'base_price': 44999.00, 'image': 'devices/console_placeholder.jpg'},
        {'category': gaming_cat, 'brand': 'Microsoft', 'model_name': 'Xbox Series X', 'specs': '1TB SSD, Black', 'base_price': 42999.00, 'image': 'devices/console_placeholder.jpg'},
        {'category': gaming_cat, 'brand': 'Nintendo', 'model_name': 'Switch OLED', 'specs': '64GB, Neon Red/Neon Blue Joy-Con', 'base_price': 28999.00, 'image': 'devices/console_placeholder.jpg'},
        
        # TVs
        {'category': tv_cat, 'brand': 'LG', 'model_name': 'C2 OLED 55"', 'specs': '4K Smart TV, 120Hz, webOS', 'base_price': 99999.00, 'image': 'devices/tv_placeholder.jpg'},
        {'category': tv_cat, 'brand': 'Samsung', 'model_name': 'The Frame 50"', 'specs': 'QLED 4K Smart TV, Matte Display', 'base_price': 79999.00, 'image': 'devices/tv_placeholder.jpg'},
        {'category': tv_cat, 'brand': 'Sony', 'model_name': 'Bravia XR A80K 65"', 'specs': 'OLED 4K HDR Smart TV', 'base_price': 139999.00, 'image': 'devices/tv_placeholder.jpg'},
    ]

    for dev_data in devices:
        device, created = Device.objects.get_or_create(
            brand=dev_data['brand'],
            model_name=dev_data['model_name'],
            defaults={
                'category': dev_data['category'],
                'specs': dev_data['specs'],
                'base_price': dev_data['base_price'],
                'image': dev_data['image']
            }
        )
        # Always update price to INR
        device.base_price = dev_data['base_price']
        device.save()
        
        # Ensure it has an inventory item
        task, t_created = RefurbishmentTask.objects.get_or_create(
            device=device,
            defaults={'stage': 'READY', 'notes': 'Auto-populated for INR localization'}
        )
        
        inventory, i_created = Inventory.objects.get_or_create(
            task=task,
            defaults={
                'grade': random.choice(['A', 'B', 'C']),
                'final_price': float(device.base_price) * random.uniform(0.7, 0.9),
                'is_sold': False
            }
        )
        if not i_created:
            # Update price for existing inventory too
            inventory.final_price = float(device.base_price) * random.uniform(0.7, 0.9)
            inventory.save()
            
        print(f"Updated Device to INR: {device} at {device.base_price}")

if __name__ == '__main__':
    print("Populating database with INR prices...")
    populate()
    print("Done!")
