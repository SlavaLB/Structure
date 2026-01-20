from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Count
from .models import Department, Employee


def department_tree(request):
    """Главная страница"""
    # Получаем только корневые отделы (уровень 1)
    root_departments = Department.objects.filter(level=1).annotate(
        employees_count=Count('employees')
    ).values('id', 'name', 'level', 'employees_count')

    # Добавляем флаг наличия детей
    for dept in root_departments:
        dept['has_children'] = Department.objects.filter(parent_id=dept['id']).exists()

    # Общая статистика
    total_stats = {
        'total_departments': Department.objects.count(),
        'total_employees': Employee.objects.count(),
        'avg_salary': Employee.objects.aggregate(Count('salary'))['salary__count'],
    }

    context = {
        'root_departments': list(root_departments),
        'total_stats': total_stats,
    }
    return render(request, 'company_structure/tree.html', context)


def get_department_children(request, department_id):
    """Получить дочерние отделы для конкретного отдела"""
    try:
        department = get_object_or_404(Department, id=department_id)

        # Получаем дочерние отделы
        children = Department.objects.filter(parent=department).annotate(
            employees_count=Count('employees')
        ).values('id', 'name', 'level', 'employees_count')

        # Добавляем флаг наличия детей
        children_list = list(children)
        for child in children_list:
            child['has_children'] = Department.objects.filter(parent_id=child['id']).exists()

        return JsonResponse({
            'success': True,
            'children': children_list
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


def get_department_employees(request, department_id):
    """Получаем сотрудников отдела"""
    try:
        page = int(request.GET.get('page', 1))
        per_page = 50

        department = get_object_or_404(Department, id=department_id)

        # Общее количество
        total = Employee.objects.filter(department=department).count()

        # Пагинация
        start = (page - 1) * per_page
        end = start + per_page

        employees = Employee.objects.filter(department=department)[start:end].values(
            'id', 'full_name', 'position', 'salary',
            'hire_date', 'email'
        )

        return JsonResponse({
            'success': True,
            'employees': list(employees),
            'total': total,
            'page': page,
            'has_more': end < total
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=400)


def department_detail(request, department_id):
    """Страница отдела с пагинацией"""
    department = get_object_or_404(Department, id=department_id)

    # Первая страница сотрудников
    employees = Employee.objects.filter(department=department)[:50]
    total_employees = Employee.objects.filter(department=department).count()

    # Путь в иерархии
    def get_breadcrumbs(dept):
        breadcrumbs = []
        while dept:
            breadcrumbs.insert(0, dept)
            dept = dept.parent
        return breadcrumbs

    context = {
        'department': department,
        'employees': employees,
        'total_employees': total_employees,
        'has_more': total_employees > 50,
        'breadcrumbs': get_breadcrumbs(department)
    }
    return render(request, 'company_structure/department.html', context)
