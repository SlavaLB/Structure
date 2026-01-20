from django.db import models
from django.core.validators import MinValueValidator
from django.db.models import Index


class Department(models.Model):
    """Модель подразделения с иерархией до 5 уровней"""
    name = models.CharField(
        max_length=255,
        verbose_name="Название подразделения",
        db_index=True
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name="Родительское подразделение",
        db_index=True
    )
    level = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name="Уровень в иерархии",
        help_text="От 1 до 5 уровней",
        db_index=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    class Meta:
        verbose_name = "Подразделение"
        verbose_name_plural = "Подразделения"
        ordering = ['level', 'name']

    def __str__(self):
        prefix = '─' * (self.level - 1) + '├ ' if self.level > 1 else ''
        return f"{prefix}{self.name} (Ур. {self.level})"

    def save(self, *args, **kwargs):
        # Автоматически определяем уровень при сохранении
        if self.parent:
            self.level = self.parent.level + 1
        else:
            self.level = 1

        # Проверяем, чтобы уровень не превышал 5
        if self.level > 5:
            raise ValueError("Максимальная глубина иерархии - 5 уровней")

        super().save(*args, **kwargs)


class Employee(models.Model):
    """Модель сотрудника"""
    full_name = models.CharField(
        max_length=255,
        verbose_name="ФИО",
        db_index=True
    )
    position = models.CharField(
        max_length=255,
        verbose_name="Должность",
        db_index=True
    )
    hire_date = models.DateField(
        verbose_name="Дата приема на работу",
        db_index=True
    )
    salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Заработная плата",
        validators=[MinValueValidator(0)],
        db_index=True
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='employees',
        verbose_name="Подразделение",
        db_index=True
    )
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
        db_index=True
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Телефон"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ['full_name']
        indexes = [
            Index(fields=['department', 'salary']),
            Index(fields=['hire_date', 'department']),
            Index(fields=['position', 'department']),
            Index(fields=['salary']),
        ]

    def __str__(self):
        return f"{self.full_name} - {self.position}"
