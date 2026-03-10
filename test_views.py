import os
import django
from django.test import Client

def run_checks():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'refurb_store.settings')
    django.setup()

    from core.models import Inventory, User
    client = Client()
    
    # Create and login user
    username = 'testuser'
    password = 'password'
    if not User.objects.filter(username=username).exists():
        User.objects.create_user(username=username, password=password)
    client.login(username=username, password=password)

    urls = [
        '/', 
        '/category/mobiles/', 
        '/category/laptops/', 
        '/category/watches/', 
        '/category/gaming/', 
        '/category/audio/',
        '/cart/',
        '/wishlist/'
    ]
    all_passed = True
    
    # Try an existing product ID if any
    try:
        inv = Inventory.objects.filter(is_sold=False).first()
        if inv:
            urls.append(f'/product/{inv.id}/')
    except Exception as e:
        print(f"Could not fetch product ID: {e}")

    for url in urls:
        print(f"\nTesting URL: {url}")
        try:
            response = client.get(url, HTTP_HOST='127.0.0.1')
            print(f"Status: {response.status_code}")
            if response.status_code != 200:
                print(f"Error Content (first 500 chars): {response.content[:500]}")
                all_passed = False
            else:
                print("Pass.")
        except Exception as e:
            print(f"Exception for {url}: {e}")
            all_passed = False

    if all_passed:
        print("\nALL VIEWS RENDERED SUCCESSFULLY.")
    else:
        print("\nERRORS ENCOUNTERED.")

if __name__ == '__main__':
    run_checks()
