from django.contrib import admin
from inventory.models import Category,Product,Customer

# Register your models here.
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Customer)