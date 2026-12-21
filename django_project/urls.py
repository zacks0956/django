from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('book_store/', include('django_book_store.urls')),
    path('', include('django_book_store.urls')),
]
