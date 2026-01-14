import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from employees.models import Department, Employee


class Command(BaseCommand):
    help = (
        "Генерирует минимум 25 подразделений в 5 уровнях и не менее 50 000 сотрудников "
        "для демонстрации производительности."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--employees",
            type=int,
            default=50000,
            help="Количество сотрудников (по умолчанию 50000).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        employees_target = int(options["employees"])

        self.stdout.write(self.style.MIGRATE_HEADING("Создаю подразделения..."))

        # Создадим ровно 25 подразделений на 5 уровнях иерархии
        # Распределение: 1 -> 2 -> 4 -> 5 -> 13 = 25 подразделений
        level_parents = [None]
        all_departments: list[Department] = []
        
        # Количество подразделений на каждом уровне
        level_counts = [1, 2, 4, 5, 13]

        for level in range(5):
            new_level_parents: list[Department] = []
            count_for_level = level_counts[level]
            
            # Распределяем подразделения между родителями текущего уровня
            parents_count = len(level_parents)
            depts_per_parent = count_for_level // parents_count
            remainder = count_for_level % parents_count
            
            dept_counter = 1
            for parent_idx, parent in enumerate(level_parents):
                # Для некоторых родителей создаём на одно подразделение больше
                depts_to_create = depts_per_parent + (1 if parent_idx < remainder else 0)
                
                for i in range(depts_to_create):
                    if level == 0:
                        name = f"Главное подразделение"
                    else:
                        name = f"Уровень {level + 1} / Подразделение {dept_counter}"
                    dept = Department.objects.create(name=name, parent=parent)
                    all_departments.append(dept)
                    new_level_parents.append(dept)
                    dept_counter += 1
            
            level_parents = new_level_parents

        self.stdout.write(self.style.SUCCESS(f"Создано подразделений: {len(all_departments)}"))

        self.stdout.write(self.style.MIGRATE_HEADING("Создаю сотрудников..."))

        first_names = ["Иван", "Пётр", "Сергей", "Анна", "Мария", "Екатерина", "Дмитрий"]
        last_names = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецова", "Попова", "Егорова"]
        positions = ["Разработчик", "Тестировщик", "Менеджер", "Аналитик", "Дизайнер", "Администратор"]

        employees_to_create: list[Employee] = []

        base_date = date.today() - timedelta(days=365 * 5)

        for i in range(employees_target):
            full_name = f"{random.choice(last_names)} {random.choice(first_names)}"
            position = random.choice(positions)
            hire_date = base_date + timedelta(days=random.randint(0, 365 * 5))
            salary = random.randint(40_000, 250_000)
            department = random.choice(all_departments)

            employees_to_create.append(
                Employee(
                    full_name=full_name,
                    position=position,
                    hire_date=hire_date,
                    salary=salary,
                    department=department,
                )
            )

            if len(employees_to_create) >= 5000:
                Employee.objects.bulk_create(employees_to_create, batch_size=5000)
                employees_to_create.clear()
                self.stdout.write(f"Создано сотрудников: {i + 1}")

        if employees_to_create:
            Employee.objects.bulk_create(employees_to_create, batch_size=5000)

        self.stdout.write(self.style.SUCCESS(f"Всего создано сотрудников: {employees_target}"))


