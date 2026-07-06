from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Employee
from .forms import EmployeeForm
import datetime

class EmployeeModelTest(TestCase):
    def setUp(self):
        self.employee = Employee.objects.create(
            first_name="John",
            last_name="Doe",
            employee_id="EMP101",
            email="john.doe@test.com",
            phone="1234567890",
            department="IT",
            designation="Software Developer",
            date_of_joining=datetime.date(2023, 1, 1),
            salary=80000.00
        )

    def test_employee_creation(self):
        self.assertEqual(self.employee.first_name, "John")
        self.assertEqual(self.employee.last_name, "Doe")
        self.assertEqual(self.employee.employee_id, "EMP101")
        self.assertEqual(self.employee.email, "john.doe@test.com")

    def test_employee_str(self):
        self.assertEqual(str(self.employee), "John Doe (EMP101)")

    def test_full_name_property(self):
        self.assertEqual(self.employee.full_name, "John Doe")


class EmployeeFormTest(TestCase):
    def test_valid_employee_form(self):
        form_data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'employee_id': 'EMP102',
            'email': 'jane.smith@test.com',
            'phone': '0987654321',
            'department': 'HR',
            'designation': 'HR Manager',
            'date_of_joining': '2023-05-15',
            'salary': 65000.00
        }
        form = EmployeeForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_invalid_email_in_form(self):
        form_data = {
            'first_name': 'Jane',
            'last_name': 'Smith',
            'employee_id': 'EMP102',
            'email': 'not-an-email',
            'phone': '0987654321',
            'department': 'HR',
            'designation': 'HR Manager',
            'date_of_joining': '2023-05-15',
            'salary': 65000.00
        }
        form = EmployeeForm(data=form_data)
        self.assertFalse(form.is_valid())


class EmployeeViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_superuser('testadmin', 'admin@test.com', 'adminpass123')
        self.employee = Employee.objects.create(
            first_name="Alice",
            last_name="Wonderland",
            employee_id="EMP999",
            email="alice@test.com",
            phone="9999999999",
            department="RD",
            designation="Researcher",
            date_of_joining=datetime.date(2022, 12, 1),
            salary=120000.00
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employees/login.html')

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_dashboard_loads_after_login(self):
        self.client.login(username='testadmin', password='adminpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employees/dashboard.html')
        self.assertContains(response, "Alice Wonderland")

    def test_add_employee_view(self):
        self.client.login(username='testadmin', password='adminpass123')
        response = self.client.get(reverse('employee_add'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'employees/employee_form.html')

        # Post data to add a new employee
        post_data = {
            'first_name': 'Bob',
            'last_name': 'Builder',
            'employee_id': 'EMP202',
            'email': 'bob@builder.com',
            'phone': '2223334444',
            'department': 'OPS',
            'designation': 'Foreman',
            'date_of_joining': '2024-03-01',
            'salary': 70000.00
        }
        response = self.client.post(reverse('employee_add'), data=post_data)
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(Employee.objects.filter(employee_id='EMP202').exists())
