from PIL import Image, ImageDraw, ImageFont
import os

def create_placeholder(text, filename, size=(600, 600), bg_color="#ffffff", text_color="#121212"):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    img = Image.new('RGB', size, color=bg_color)
    d = ImageDraw.Draw(img)
    
    # Draw border
    d.rectangle([(20, 20), (size[0]-20, size[1]-20)], outline="#e0e0e0", width=4)
    
    # Try to load a font, otherwise use default
    try:
        font = ImageFont.truetype("arial.ttf", 60)
    except:
        font = ImageFont.load_default()
    
    # Basic centered text
    text_width = d.textlength(text, font=font) if hasattr(d, 'textlength') else 300
    position = ((size[0] - text_width) / 2, size[1] / 2 - 30)
    
    d.text(position, text, fill=text_color, font=font)
    img.save(filename)
    print(f"Created {filename}")

if __name__ == "__main__":
    base_dir = os.path.join(os.path.dirname(__file__), 'media', 'devices')
    os.makedirs(base_dir, exist_ok=True)
    
    categories = [
        ('Smartphone', 'phone_placeholder.jpg'),
        ('Laptop', 'laptop_placeholder.jpg'),
        ('Tablet', 'tablet_placeholder.jpg'),
        ('Smartwatch', 'watch_placeholder.jpg'),
        ('Audio & Speakers', 'audio_placeholder.jpg'),
        ('Gaming Console', 'console_placeholder.jpg'),
        ('Smart TV', 'tv_placeholder.jpg'),
    ]
    
    for label, filename in categories:
        create_placeholder(label, os.path.join(base_dir, filename))
