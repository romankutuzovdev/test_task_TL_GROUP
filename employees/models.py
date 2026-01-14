from django.db import models


class Department(models.Model):
    """
    Подразделение компании.
    Имеет иерархию до 5 уровней за счёт ссылки на родительское подразделение.
    """

    name = models.CharField("Название", max_length=255)
    parent = models.ForeignKey(
        "self",
        verbose_name="Родительское подразделение",
        on_delete=models.CASCADE,
        related_name="children",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Подразделение"
        verbose_name_plural = "Подразделения"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    @property
    def level(self) -> int:
        """
        Уровень вложенности подразделения (1 — корневое).
        """
        level = 1
        parent = self.parent
        while parent:
            level += 1
            parent = parent.parent
        return level

    def get_total_employees_count(self, employees_count_map: dict[int, int] = None) -> int:
        """
        Возвращает общее количество сотрудников в подразделении и всех дочерних подразделениях.
        Если передан employees_count_map, использует его для оптимизации.
        """
        if employees_count_map is None:
            # Если карта не передана, считаем напрямую (медленнее)
            total = self.employees.count()
            for child in self.children.all():
                total += child.get_total_employees_count()
            return total
        else:
            # Используем предвычисленную карту
            total = employees_count_map.get(self.id, 0)
            return total


class Employee(models.Model):
    """
    Сотрудник компании.
    """

    full_name = models.CharField("ФИО", max_length=255)
    position = models.CharField("Должность", max_length=255)
    hire_date = models.DateField("Дата приёма на работу")
    salary = models.DecimalField("Размер заработной платы", max_digits=12, decimal_places=2)
    department = models.ForeignKey(
        Department,
        verbose_name="Подразделение",
        on_delete=models.PROTECT,
        related_name="employees",
    )

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        indexes = [
            models.Index(fields=["department"]),
            models.Index(fields=["full_name"]),
        ]

    def __str__(self) -> str:
        return self.full_name
