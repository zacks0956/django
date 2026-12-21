from django.contrib import admin
from .models import Employee, Bookstore, Book, Order, Bookstore_Numbering

# Register your models here.
admin.site.register(Employee)
admin.site.register(Bookstore)
admin.site.register(Book)
admin.site.register(Order)
admin.site.register(Bookstore_Numbering)
