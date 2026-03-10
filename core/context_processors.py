from .models import DeviceCategory

def categories_processor(request):
    return {
        'all_categories': DeviceCategory.objects.all().order_by('name')
    }
