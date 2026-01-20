from django.contrib import admin
from django.utils.html import format_html
from .models import Department, Employee


def salary(obj):
    """Форматирование зарплаты с разделителями тысяч"""
    if obj.salary:
        # Формат: 100 000 ₽
        return f"{obj.salary:,.0f} ₽".replace(",", " ")
    return "-"


class EmployeeInline(admin.TabularInline):
    """Встроенное отображение сотрудников в подразделении"""
    model = Employee
    extra = 0
    fields = ('full_name', 'position', 'salary_display', 'hire_date', 'email')
    readonly_fields = ('full_name', 'position', 'salary_display', 'hire_date', 'email')
    can_delete = False
    show_change_link = True

    def salary_display(self, obj):
        """Форматирование зарплаты с разделителями тысяч"""
        return salary(obj)

    salary_display.short_description = "Зарплата"


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """Админка для подразделений с таблицей сотрудников"""
    list_display = ('name', 'parent', 'level', 'employees_count', 'avg_salary')
    list_filter = ('level',)
    search_fields = ('name',)
    ordering = ('level', 'name')
    readonly_fields = ('level', 'created_at')
    inlines = [EmployeeInline]

    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'parent', 'level')
        }),
        ('Дополнительно', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def employees_count(self, obj):
        """Количество сотрудников в отделе"""
        count = obj.employees.count()
        url = f"/admin/company_structure/employee/?department__id__exact={obj.id}"
        return format_html(
            '<a href="{}">{}</a>',
            url,
            f"{count} чел."
        )

    employees_count.short_description = 'Сотрудников'
    employees_count.admin_order_field = 'employees__count'

    def avg_salary(self, obj):
        """Средняя зарплата в отделе"""
        from django.db.models import Avg
        avg = obj.employees.aggregate(avg_salary=Avg('salary'))['avg_salary']
        if avg:
            return f"{avg:,.0f} ₽".replace(",", " ")
        return "-"

    avg_salary.short_description = 'Средняя зарплата'


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """Админка для сотрудников"""
    list_display = ('full_name', 'position', 'department', 'salary_display', 'hire_date', 'email')
    list_filter = ('department', 'position', 'hire_date')
    search_fields = ('full_name', 'email', 'position', 'phone')
    ordering = ('full_name',)
    list_per_page = 50
    list_select_related = ('department',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('full_name', 'position', 'department')
        }),
        ('Трудовая информация', {
            'fields': ('hire_date', 'salary')
        }),
        ('Контактная информация', {
            'fields': ('email', 'phone')
        }),
        ('Системная информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('created_at',)

    def salary_display(self, obj):
        """Форматирование зарплаты с разделителями тысяч"""
        return salary(obj)

    salary_display.short_description = 'Зарплата'
    salary_display.admin_order_field = 'salary'
