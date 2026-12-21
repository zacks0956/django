from django import forms
from .models import Employee, Book, Bookstore 

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = '__all__'

class BookstoreForm(forms.ModelForm):
    class Meta:
        model = Bookstore
        fields = ['bs_code', 'bs_name', 'tel_no', 'address_number', 'address', 'sale']
        labels = {
            'bs_code': '書店コード',
            'bs_name': '書店名',
            'tel_no': '電話番号',
            'address_number': '郵便番号',
            'address': '住所',
            'sale': '割引率',
        }
        widgets = {
            'bs_code': forms.TextInput(attrs={'maxlength': '6'}),
            'bs_name': forms.TextInput(attrs={'maxlength': '32'}),
            'tel_no': forms.TextInput(attrs={'maxlength': '13', 'pattern': r'^[0-9\-]+$'}),
            'address_number': forms.TextInput(attrs={'maxlength': '8'}),
            'address': forms.TextInput(attrs={'maxlength': '40'}),
            'sale': forms.NumberInput(attrs={'min': '0', 'max': '99'}),
        }

    def clean_bs_code(self):
        bs_code = self.cleaned_data.get('bs_code')
        if Bookstore.objects.filter(bs_code=bs_code).exists():
            raise forms.ValidationError(f'書店コード「{bs_code}」は既に使用されています。')
        return bs_code

    def clean_sale(self):
        sale = self.cleaned_data.get('sale')
        if sale is not None and not (0 <= sale <= 99):
            raise forms.ValidationError('割引率は0〜99の範囲で入力してください。')
        return sale

# forms.py
from django import forms
from .models import Bookstore

class BookstoreUpdateForm(forms.ModelForm):
    class Meta:
        model = Bookstore
        fields = ['bs_code', 'bs_name', 'tel_no', 'address_number', 'address', 'sale']
        labels = {
            'bs_code': '書店コード',
            'bs_name': '書店名',
            'tel_no': '電話番号',
            'address_number': '郵便番号',
            'address': '住所',
            'sale': '割引率',
        }
        widgets = {
            'bs_code': forms.TextInput(attrs={'readonly': 'readonly'}),  
            'bs_name': forms.TextInput(attrs={'maxlength': '32'}),
            'tel_no': forms.TextInput(attrs={'maxlength': '13'}),
            'address_number': forms.TextInput(attrs={'maxlength': '8'}),
            'address': forms.TextInput(attrs={'maxlength': '40'}),
            'sale': forms.NumberInput(attrs={'min': '0', 'max': '99'}),
        }