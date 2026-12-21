import csv
import datetime
from functools import wraps

from django.db.models import Sum
from django.db.models.functions import TruncMonth, TruncYear
from django.http import HttpResponse
from django.shortcuts import render, redirect
from .forms import EmployeeForm, BookstoreForm, BookstoreUpdateForm
from .models import Employee, Book, Bookstore, Bookstore_Numbering, Order_Detail, Order


def employee_session_required(view):
    @wraps(view)
    def wrapped_view(request, *args, **kwargs):
        if 'employee_no' not in request.session:
            return redirect('book_store:login')
        return view(request, *args, **kwargs)

    return wrapped_view


def login_view(request):
    if request.method == 'POST':
        employee_no = request.POST.get('employee_no', '').strip()
        password = request.POST.get('password', '').strip()

        try:
            employee = Employee.objects.get(employee_no=employee_no, password=password)

            request.session.flush()
            request.session['employee_no'] = employee.employee_no
            request.session['employee_name'] = employee.employee_name

            return redirect('book_store:index')
        except Employee.DoesNotExist:
            return render(request, 'book_store/login.html', {
                'error_message': '社員番号またはパスワードが正しくありません。'
            })
    else:
        return render(request, 'book_store/login.html')


# メニュー画面
@employee_session_required
def index(request):
    return render(request, 'book_store/index.html')


# ログアウト処理
def logout_view(request):
    request.session.flush()
    return redirect('book_store:login')


# 書店登録
@employee_session_required
def bs_register(request):
    if request.method == 'POST':
        form = BookstoreForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('book_store:index')
    else:
        form = BookstoreForm()

    return render(request, 'book_store/register.html', {'form': form})


# 書店検索
@employee_session_required
def bs_search(request):
    bookstores = Bookstore.objects.filter(delete_flag=False)
    if (request.method == 'POST'):
        bs_code = request.POST.get('bs_code', '').strip()
        bs_name = request.POST.get('bs_name', '').strip()
        tel_no = request.POST.get('tel_no', '').strip()
        address_number = request.POST.get('address_number', '').strip()
        address = request.POST.get('address', '').strip()
        sale = request.POST.get('sale', '').strip()

        if bs_code:
            bookstores = bookstores.filter(bs_code__icontains=bs_code)
        if bs_name:
            bookstores = bookstores.filter(bs_name__icontains=bs_name)
        if tel_no:
            bookstores = bookstores.filter(tel_no__icontains=tel_no)
        if address_number:
            bookstores = bookstores.filter(address_number__icontains=address_number)
        if address:
            bookstores = bookstores.filter(address__icontains=address)
        if sale:
            bookstores = bookstores.filter(sale__icontains=sale)
    return render(request, 'book_store/search.html', {'bookstores': bookstores})


# 書店削除
@employee_session_required
def bs_delete(request, bs_code):
    try:
        bookstore = Bookstore.objects.get(bs_code=bs_code, delete_flag=False)
    except Bookstore.DoesNotExist:
        return redirect('book_store:bs_search')

    if request.method == 'POST':
        bookstore.delete_flag = True
        bookstore.save(update_fields=['delete_flag'])
        return redirect('book_store:bs_search')

    return render(request, 'book_store/delete.html', {'bookstore': bookstore})


# 書店更新
@employee_session_required
def bs_update(request, bs_code):
    try:
        bookstore = Bookstore.objects.get(bs_code=bs_code, delete_flag=False)
    except Bookstore.DoesNotExist:
        return redirect('book_store:bs_search')

    if request.method == 'POST':
        form = BookstoreUpdateForm(request.POST, instance=bookstore)
        if form.is_valid():
            form.save()
            return redirect('book_store:bs_search')
    else:
        form = BookstoreUpdateForm(instance=bookstore)

    return render(request, 'book_store/update.html', {'form': form, 'bookstore': bookstore})


# 書店詳細
@employee_session_required
def bookstore_detail(request, bs_code):
    try:
        bookstore = Bookstore.objects.get(bs_code=bs_code, delete_flag=False)
    except Bookstore.DoesNotExist:
        return redirect('book_store:bs_search')

    return render(request, 'book_store/bs_details.html', {'bookstore': bookstore})


# 月別受注明細
def order_month(request, bs_code):
    try:
        bookstore = Bookstore.objects.get(bs_code=bs_code, delete_flag=False)
    except Bookstore.DoesNotExist:
        return redirect('book_store:bs_search')
    details = Order_Detail.objects.filter(order_no__bs_code=bookstore)

    year = request.GET.get('year')
    month = request.GET.get('month')

    if year:
        details = details.filter(order_no__order_date__year=year)
    if month:
        details = details.filter(order_no__order_date__month=month)

    total_qty = sum(item.order_quantity for item in details)
    total_price = sum(item.order_price for item in details)

    return render(request, 'book_store/order_month.html', {
        'bookstore': bookstore,
        'order_details': details,
        'year': year,
        'month': month,
        'total_qty': total_qty,
        'total_price': total_price,
    })


# 年別受注明細
def order_year(request, bs_code):
    try:
        bookstore = Bookstore.objects.get(bs_code=bs_code, delete_flag=False)
    except Bookstore.DoesNotExist:
        return redirect('book_store:bs_search')

    yearly_summary = (
        Order_Detail.objects.filter(order_no__bs_code=bookstore)
        .annotate(year=TruncYear('order_no__order_date'))
        .values('year')
        .annotate(
            total_quantity=Sum('order_quantity'),
            total_price=Sum('order_price')
        )
        .order_by('-year')
    )

    all_qty = sum(item['total_quantity'] for item in yearly_summary)
    all_price = sum(item['total_price'] for item in yearly_summary)

    return render(request, 'book_store/order_year.html', {
        'bookstore': bookstore,
        'yearly_summary': yearly_summary,
        'all_qty': all_qty,
        'all_price': all_price,
    })


# 書籍別受注詳細
def order_book(request, bs_code):
    try:
        bookstore = Bookstore.objects.get(bs_code=bs_code, delete_flag=False)
    except Bookstore.DoesNotExist:
        return redirect('book_store:bs_search')
    book_orders = (
        Book.objects.filter(book_order_details__order_no__bs_code=bookstore)
        .annotate(
            total_quantity=Sum('book_order_details__order_quantity'),
            total_price=Sum('book_order_details__order_price')
        )
        .distinct()
        .order_by('book_code')
    )

    total_qty = sum(item.total_quantity for item in book_orders)
    total_price = sum(item.total_price for item in book_orders)

    context = {
        'bookstore': bookstore,
        'book_orders': book_orders,
        'total_qty': total_qty,
        'total_price': total_price,
    }
    return render(request, 'book_store/order_book.html', context)


# 書籍検索画面
def book_search(request):
    books = Book.objects.all()
    return render(request, 'book_store/book_search.html', {'books': books})


# 削除済み書店の一覧・検索
def bs_deleted_list(request):
    bookstores = Bookstore.objects.filter(delete_flag=True).order_by('bs_code')

    if request.method == 'POST':
        bs_code = request.POST.get('bs_code', '').strip()
        bs_name = request.POST.get('bs_name', '').strip()
        if bs_code:
            bookstores = bookstores.filter(bs_code__icontains=bs_code)
        if bs_name:
            bookstores = bookstores.filter(bs_name__icontains=bs_name)

    return render(request, 'book_store/deleted_list.html', {'bookstores': bookstores})


# 書店の復元実行
def bs_restore(request, bs_code):
    if request.method == 'POST':
        bookstore = Bookstore.objects.filter(bs_code=bs_code, delete_flag=True).first()
        if bookstore:
            bookstore.delete_flag = False
            bookstore.save()
    return redirect('book_store:bs_deleted_list')


# ==========================================
# 追加機能1: 書店別受注ランキング
# ==========================================
@employee_session_required
def order_ranking(request):
    start_date_str = request.GET.get('start_date', '').strip()
    end_date_str = request.GET.get('end_date', '').strip()
    error_message = ''
    rankings = []
    searched = False

    if start_date_str or end_date_str:
        searched = True
        if not start_date_str or not end_date_str:
            error_message = '集計開始日と集計終了日の両方を入力してください。'
        else:
            try:
                start_date = datetime.date.fromisoformat(start_date_str)
                end_date = datetime.date.fromisoformat(end_date_str)
            except ValueError:
                error_message = '日付の形式が正しくありません（YYYY-MM-DD形式で入力してください）。'
            else:
                if start_date > end_date:
                    error_message = '集計開始日は集計終了日以前の日付を指定してください。'
                else:
                    # 受注テーブル(Order)を直接集計し、明細結合による重複合算を防止
                    # 同額の場合は書店コード(bs_code)の昇順で並べる
                    aggregated = (
                        Order.objects.filter(order_date__range=(start_date, end_date))
                        .values('bs_code', 'bs_code__bs_name', 'bs_code__delete_flag')
                        .annotate(total_order_amount=Sum('order_sum'))
                        .order_by('-total_order_amount', 'bs_code')
                    )

                    # 順位付け（同額同順位：1位, 1位, 3位...）
                    prev_amount = None
                    current_rank = 0
                    for idx, row in enumerate(aggregated, start=1):
                        amount = row['total_order_amount'] or 0
                        if amount != prev_amount:
                            current_rank = idx
                            prev_amount = amount
                        rankings.append({
                            'rank': current_rank,
                            'bs_code': row['bs_code'],
                            'bs_name': row['bs_code__bs_name'],
                            'is_deleted': row['bs_code__delete_flag'],
                            'total_order_amount': amount,
                        })

    return render(request, 'book_store/order_ranking.html', {
        'start_date': start_date_str,
        'end_date': end_date_str,
        'rankings': rankings,
        'error_message': error_message,
        'searched': searched,
    })


# ==========================================
# 追加機能2: 書店一覧のCSV出力
# ==========================================
def _sanitize_csv_cell(value):
    """Excel等の表計算ソフトで数式として解釈・実行されるのを防ぐ"""
    if value is None:
        return ''
    text = str(value)
    if text.startswith(('=', '+', '-', '@', '\t', '\r')):
        return "'" + text
    return text


@employee_session_required
def bs_export_csv(request):
    # Excelで文字化けしにくい UTF-8 (BOM付き) を使用
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="bookstore_list.csv"'

    writer = csv.writer(response, quoting=csv.QUOTE_MINIMAL)
    # 見出し行（0件の場合も必ず出力）
    writer.writerow(['書店コード', '書店名', '電話番号', '郵便番号', '住所', '割引率'])

    # 削除フラグが立っていない有効な書店のみを全件取得
    bookstores = Bookstore.objects.filter(delete_flag=False).order_by('bs_code')

    for bs in bookstores:
        writer.writerow([
            _sanitize_csv_cell(bs.bs_code),
            _sanitize_csv_cell(bs.bs_name),
            _sanitize_csv_cell(bs.tel_no),
            _sanitize_csv_cell(bs.address_number),
            _sanitize_csv_cell(bs.address),
            bs.sale,
        ])

    return response
