from django.urls import path
from .views import department_tree, department_detail, get_department_children, get_department_employees

app_name = 'company_structure'

urlpatterns = [
    path('', department_tree, name='tree'),
    path('department/<int:department_id>/', department_detail, name='department_detail'),
    path('api/department/<int:department_id>/children/', get_department_children, name='get_children'),
    path('api/department/<int:department_id>/employees/', get_department_employees, name='get_employees'),
]
