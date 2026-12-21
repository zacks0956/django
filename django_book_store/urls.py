from django.urls import path
from . import views

app_name = 'book_store'

urlpatterns = [
    path('', views.login_view, name='book_store'),
    path('login/', views.login_view, name='login'),
    path('index/', views.index, name='index'),
    path('logout/', views.logout_view, name='logout'),
    path('search/', views.bs_search, name='bs_search'),
    path('register/', views.bs_register, name='bs_register'),
    path('detail/<str:bs_code>/', views.bookstore_detail, name='bs_detail'),
    path('update/<str:bs_code>/', views.bs_update, name='bs_update'),
    path('delete/<str:bs_code>/', views.bs_delete, name='bs_delete'),
    path('detail/<str:bs_code>/', views.bookstore_detail, name='bs_detail'),
    path('order_month/<str:bs_code>/', views.order_month, name='order_month'),
    path('order_year/<str:bs_code>/', views.order_year, name='order_year'),
    path('order_book/<str:bs_code>/', views.order_book, name='order_book'),
    path('book_search/', views.book_search, name='book_search'),
    path('bookstore/deleted/', views.bs_deleted_list, name='bs_deleted_list'),
    path('bookstore/restore/<str:bs_code>/', views.bs_restore, name='bs_restore'),
    path('order_ranking/', views.order_ranking, name='order_ranking'),
    path('bookstore/export_csv/', views.bs_export_csv, name='bs_export_csv'),
]
