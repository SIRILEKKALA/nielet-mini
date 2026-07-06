from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Avg, Count
from django.core.paginator import Paginator
from .models import Employee
from .forms import EmployeeForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
        
    return render(request, 'employees/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('login')

@login_required
def dashboard_view(request):
    query = request.GET.get('q', '').strip()
    dept_filter = request.GET.get('department', '').strip()
    
    employees_list = Employee.objects.all().order_by('-created_at')
    
    # Filtering based on search query
    if query:
        employees_list = employees_list.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(employee_id__icontains=query) |
            Q(designation__icontains=query)
        )
        
    # Filtering based on department selection
    if dept_filter:
        employees_list = employees_list.filter(department=dept_filter)
        
    # Calculate key metrics
    total_employees = Employee.objects.count()
    avg_salary = Employee.objects.aggregate(avg=Avg('salary'))['avg'] or 0.00
    
    # Department breakdown for statistics display
    dept_stats = Employee.objects.values('department').annotate(count=Count('id'))
    dept_counts = {item['department']: item['count'] for item in dept_stats}
    
    # Pagination
    paginator = Paginator(employees_list, 8)  # Show 8 employees per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'selected_dept': dept_filter,
        'total_employees': total_employees,
        'avg_salary': avg_salary,
        'dept_counts': dept_counts,
        'departments': Employee.DEPARTMENT_CHOICES,
    }
    return render(request, 'employees/dashboard.html', context)

@login_required
def employee_add(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f"Employee {employee.full_name} added successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Error adding employee. Please check the details.")
    else:
        form = EmployeeForm()
        
    return render(request, 'employees/employee_form.html', {'form': form, 'title': 'Add Employee'})

@login_required
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f"Employee {employee.full_name} updated successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Error updating employee. Please check the details.")
    else:
        form = EmployeeForm(instance=employee)
        
    return render(request, 'employees/employee_form.html', {'form': form, 'title': 'Update Employee', 'employee': employee})

@login_required
def employee_delete(request, pk):
    if request.method == 'POST':
        employee = get_object_or_404(Employee, pk=pk)
        name = employee.full_name
        employee.delete()
        messages.success(request, f"Employee {name} deleted successfully.")
    else:
        messages.error(request, "Invalid request method for deletion.")
    return redirect('dashboard')
