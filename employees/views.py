from collections import defaultdict

from django.db.models import Prefetch
from django.shortcuts import render

from .models import Department, Employee


def department_tree(request):
    """
    Выводит древовидную структуру подразделений с сотрудниками.
    Дерево по умолчанию свёрнуто (используем Bootstrap collapse).
    """
    # Предзагружаем сотрудников для всех подразделений, чтобы избежать N+1 запросов.
    employees_qs = Employee.objects.all().only(
        "id", "full_name", "position", "hire_date", "salary", "department_id"
    )
    departments = (
        Department.objects.all()
        .select_related("parent")
        .prefetch_related(Prefetch("employees", queryset=employees_qs))
        .order_by("name")
    )

    # Строим дерево в памяти: parent_id -> [children]
    children_map: dict[int | None, list[Department]] = defaultdict(list)
    departments_dict: dict[int, Department] = {}
    
    for dept in departments:
        children_map[dept.parent_id].append(dept)
        departments_dict[dept.id] = dept

    # Вычисляем общее количество сотрудников для каждого подразделения
    # (включая всех потомков) рекурсивно снизу вверх
    total_employees_map: dict[int, int] = {}
    
    def calculate_total_employees(dept_id: int) -> int:
        """Рекурсивно вычисляет общее количество сотрудников в подразделении и всех потомках."""
        if dept_id in total_employees_map:
            return total_employees_map[dept_id]
        
        dept = departments_dict.get(dept_id)
        if not dept:
            return 0
        
        # Количество сотрудников в самом подразделении
        direct_count = len(dept.employees.all())
        
        # Суммируем количество сотрудников во всех дочерних подразделениях
        children_total = 0
        for child in children_map.get(dept_id, []):
            children_total += calculate_total_employees(child.id)
        
        total = direct_count + children_total
        total_employees_map[dept_id] = total
        return total
    
    # Вычисляем для всех подразделений, начиная с корневых
    # Это автоматически обработает все дочерние подразделения рекурсивно
    root_departments = children_map[None]
    for root_dept in root_departments:
        calculate_total_employees(root_dept.id)

    context = {
        "root_departments": root_departments,
        "children_map": children_map,
        "total_employees_map": total_employees_map,
    }
    return render(request, "employees/department_tree.html", context)
