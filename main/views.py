from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count
from .models import Application, Category
from .forms import CustomUserCreationForm, ApplicationForm, CategoryForm, ApplicationStatusForm


def home(request):
    completed_applications = Application.objects.filter(status='completed')[:4]
    in_progress_count = Application.objects.filter(status='in_progress').count()

    context = {
        'completed_applications': completed_applications,
        'in_progress_count': in_progress_count,
    }
    return render(request, 'main/home.html', context)


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('profile')
    else:
        form = CustomUserCreationForm()

    return render(request, 'main/register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect('admin_dashboard')
            return redirect('profile')
        else:
            messages.error(request, 'Неверный логин или пароль')

    return render(request, 'main/login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы')
    return redirect('home')


@login_required
def profile(request):
    applications = Application.objects.filter(user=request.user)

    # Фильтрация по статусу
    status_filter = request.GET.get('status')
    if status_filter:
        applications = applications.filter(status=status_filter)

    context = {
        'applications': applications,
    }
    return render(request, 'main/profile.html', context)


@login_required
def create_application(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, 'Заявка успешно создана!')
            return redirect('profile')
    else:
        form = ApplicationForm()

    context = {
        'form': form,
    }
    return render(request, 'main/create_application.html', context)


@login_required
def delete_application(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)

    # Проверяем, можно ли удалить заявку
    if application.status not in ['new']:
        messages.error(request, 'Нельзя удалить заявку, которая уже в работе или выполнена')
        return redirect('profile')

    if request.method == 'POST':
        application.delete()
        messages.success(request, 'Заявка успешно удалена')
        return redirect('profile')

    return render(request, 'main/confirm_delete.html', {'application': application})


def is_admin(user):
    return user.is_superuser


@user_passes_test(is_admin)
def admin_dashboard(request):
    applications = Application.objects.all()
    categories = Category.objects.all()

    context = {
        'applications': applications,
        'categories': categories,
    }
    return render(request, 'main/admin_dashboard.html', context)


@user_passes_test(is_admin)
def update_application_status(request, pk):
    application = get_object_or_404(Application, pk=pk)

    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, request.FILES, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, 'Статус заявки обновлен')
            return redirect('admin_dashboard')
    else:
        form = ApplicationStatusForm(instance=application)

    context = {
        'form': form,
        'application': application,
    }
    return render(request, 'main/update_status.html', context)


@user_passes_test(is_admin)
def manage_categories(request):
    if request.method == 'POST':
        if 'add' in request.POST:
            form = CategoryForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Категория добавлена')
                return redirect('manage_categories')
        elif 'delete' in request.POST:
            category_id = request.POST.get('category_id')
            category = get_object_or_404(Category, pk=category_id)
            category.delete()
            messages.success(request, 'Категория удалена')
            return redirect('manage_categories')
    else:
        form = CategoryForm()

    categories = Category.objects.all()
    context = {
        'form': form,
        'categories': categories,
    }
    return render(request, 'main/manage_categories.html', context)