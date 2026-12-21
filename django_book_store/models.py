from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

# Create your models here.
# 書店採番コード


class Bookstore_Numbering(models.Model):
    bs_code = models.IntegerField(primary_key=True)

    def __str__(self):
        return '<Bookstore_Numbering: {}>'.format(self.bs_code)

# 従業員情報


class Employee(models.Model):
    employee_no = models.CharField(max_length=6, unique=True, primary_key=True)
    employee_name = models.CharField(max_length=32)
    password = models.CharField(max_length=6)

    def __str__(self):
        return '<Employee: {}>'.format(self.employee_no)


# 書店テーブル
class Bookstore(models.Model):
    bs_code = models.CharField(max_length=6, unique=True, primary_key=True)
    bs_name = models.CharField(max_length=32)
    tel_no = models.CharField(max_length=13)
    address_number = models.CharField(max_length=8)
    address = models.CharField(max_length=40)
    sale = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)]
    )
    delete_flag = models.BooleanField(default=False)

    def __str__(self):
        return '<Bookstore: {}>'.format(self.bs_code)


# 書籍情報
class Book(models.Model):
    book_code = models.CharField(max_length=6, unique=True, primary_key=True)
    book_name = models.CharField(max_length=32)
    price = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999999)]
    )
    stock = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99999999)]
    )

    def __str__(self):
        return '<Book: {}>'.format(self.book_code)


# 受注テーブル
class Order(models.Model):
    order_no = models.CharField(max_length=6, unique=True, primary_key=True)
    bs_code = models.ForeignKey(
        Bookstore,
        to_field='bs_code',
        db_column='bs_code',
        on_delete=models.PROTECT,
        related_name='bookstore_orders',
    )
    employee_no = models.ForeignKey(
        Employee,
        to_field='employee_no',
        db_column='employee_no',
        on_delete=models.PROTECT,
        related_name='employee_orders',
    )
    order_sum = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(999999999999)]
    )
    order_detail_count = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(99)]
    )
    deliver_date = models.DateField()
    order_date = models.DateField()

    def __str__(self):
        return '<Order: {}>'.format(self.order_no)


# 受注明細テーブル
class Order_Detail(models.Model):
    order_no = models.ForeignKey(
        Order,
        to_field='order_no',
        db_column='order_no',
        on_delete=models.PROTECT,
        related_name='order_details',
    )
    book_code = models.ForeignKey(
        Book,
        to_field='book_code',
        db_column='book_code',
        on_delete=models.PROTECT,
        related_name='book_order_details',
    )
    order_quantity = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999)]
    )
    order_price = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(9999999999)]
    )

    def __str__(self):
        return '<Order_Detail: {}>'.format(self.order_no)
