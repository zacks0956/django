from django.test import TestCase

from .models import Bookstore, Employee


class LoginSessionTests(TestCase):
    def setUp(self):
        Employee.objects.create(
            employee_no='000001',
            employee_name='テスト社員',
            password='secret',
        )

    def test_login_stores_employee_in_session(self):
        response = self.client.post(
            '/book_store/login/',
            {'employee_no': '000001', 'password': 'secret'},
        )

        self.assertRedirects(response, '/book_store/index/')
        self.assertEqual(self.client.session['employee_no'], '000001')
        self.assertEqual(self.client.session['employee_name'], 'テスト社員')

    def test_invalid_login_does_not_create_employee_session(self):
        response = self.client.post(
            '/book_store/login/',
            {'employee_no': '000001', 'password': 'wrong'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('employee_no', self.client.session)

    def test_protected_view_redirects_without_employee_session(self):
        response = self.client.get('/book_store/bookstore/search/')

        self.assertRedirects(response, '/book_store/login/')


class BookstoreDeleteFlagTests(TestCase):
    def setUp(self):
        session = self.client.session
        session['employee_no'] = '000001'
        session.save()
        Bookstore.objects.create(
            bs_code='000001',
            bs_name='表示対象',
            tel_no='03-1234-5678',
            address_number='1000001',
            address='東京都千代田区',
            sale=10,
        )
        Bookstore.objects.create(
            bs_code='000002',
            bs_name='削除済み',
            tel_no='03-1234-5679',
            address_number='1000002',
            address='東京都千代田区',
            sale=10,
            delete_flag=True,
        )

    def test_search_hides_deleted_bookstores(self):
        response = self.client.get('/book_store/search/')

        self.assertContains(response, '表示対象')
        self.assertNotContains(response, '削除済み')

    def test_delete_sets_delete_flag_without_removing_record(self):
        response = self.client.post('/book_store/delete/000001/')

        self.assertRedirects(response, '/book_store/search/')
        bookstore = Bookstore.objects.get(bs_code='000001')
        self.assertTrue(bookstore.delete_flag)
