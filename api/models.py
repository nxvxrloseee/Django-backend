from datetime import date
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError


class User(AbstractUser):
    """Custom User model with role-based access"""
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('trainer', 'Тренер'),
        ('manager', 'Руководитель'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='admin')
    trainer = models.OneToOneField('Trainer', on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name='user_account')

    class Meta:
        db_table = 'api_user'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Trainer(models.Model):
    """Trainer model"""
    name = models.CharField(max_length=50, verbose_name='Имя')
    surname = models.CharField(max_length=50, verbose_name='Фамилия')
    secondname = models.CharField(max_length=50, blank=True, verbose_name='Отчество')
    specialization = models.CharField(max_length=100, verbose_name='Специализация')
    phone = models.CharField(max_length=20, unique=True, verbose_name='Телефон')

    class Meta:
        db_table = 'api_trainer'
        verbose_name = 'Тренер'
        verbose_name_plural = 'Тренеры'

    def __str__(self):
        return f"{self.surname} {self.name}"


class Client(models.Model):
    """Client model"""
    name = models.CharField(max_length=50, verbose_name='Имя')
    surname = models.CharField(max_length=50, verbose_name='Фамилия')
    secondname = models.CharField(max_length=50, blank=True, verbose_name='Отчество')
    phone = models.CharField(max_length=20, unique=True, verbose_name='Телефон')
    email = models.EmailField(null=True, blank=True, verbose_name='Email')
    birth_date = models.DateField(verbose_name='Дата рождения')
    registration_date = models.DateField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        db_table = 'api_client'
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'

    def __str__(self):
        return f"{self.surname} {self.name}"


class MembershipType(models.Model):
    """Membership type model"""
    name = models.CharField(max_length=50, verbose_name='Название')
    duration_days = models.IntegerField(verbose_name='Длительность (дней)')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    description = models.TextField(null=True, blank=True, verbose_name='Описание')

    class Meta:
        db_table = 'api_membershiptype'
        verbose_name = 'Тип абонемента'
        verbose_name_plural = 'Типы абонементов'

    def clean(self):
        if self.price < 0:
            raise ValidationError('Цена не может быть отрицательной')

    def __str__(self):
        return self.name


class Membership(models.Model):
    """Membership model"""
    STATUS_CHOICES = [
        ('Активен', 'Активен'),
        ('Приостановлен', 'Приостановлен'),
        ('Истёк', 'Истёк')
    ]
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент')
    type = models.ForeignKey(MembershipType, on_delete=models.PROTECT, verbose_name='Тип')
    start_date = models.DateField(verbose_name='Дата начала')
    end_date = models.DateField(verbose_name='Дата окончания')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name='Статус')

    class Meta:
        db_table = 'api_membership'
        verbose_name = 'Абонемент'
        verbose_name_plural = 'Абонементы'

    def save(self, *args, **kwargs):
        if self.end_date < date.today():
            self.status = 'Истёк'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.client} - {self.type}"


class Hall(models.Model):
    """Hall model"""
    name = models.CharField(max_length=50, unique=True, verbose_name='Название')
    capacity = models.IntegerField(verbose_name='Вместимость')
    equipment = models.TextField(null=True, blank=True, verbose_name='Оборудование')

    class Meta:
        db_table = 'api_hall'
        verbose_name = 'Зал'
        verbose_name_plural = 'Залы'

    def __str__(self):
        return self.name


class Training(models.Model):
    """Training model"""
    STATUS_CHOICES = [
        ('Запланирована', 'Запланирована'),
        ('Отменена', 'Отменена'),
        ('Завершена', 'Завершена')
    ]
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, verbose_name='Тренер')
    training_type = models.ForeignKey(MembershipType, on_delete=models.CASCADE, verbose_name='Тип тренировки')
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, verbose_name='Зал')
    date_time = models.DateTimeField(verbose_name='Дата и время')
    max_clients = models.IntegerField(verbose_name='Максимум клиентов')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name='Статус')

    class Meta:
        db_table = 'api_training'
        verbose_name = 'Тренировка'
        verbose_name_plural = 'Тренировки'

    def __str__(self):
        return f"{self.training_type} - {self.date_time}"


class Attendance(models.Model):
    """Attendance model"""
    STATUS_CHOICES = [
        ('Записан', 'Записан'),
        ('Посетил', 'Посетил'),
        ('Отмена', 'Отмена'),
        ('Неявка', 'Неявка')
    ]
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент')
    training = models.ForeignKey(Training, on_delete=models.CASCADE, verbose_name='Тренировка')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name='Статус')
    is_present = models.BooleanField(default=False, verbose_name='Присутствовал')
    check_in_time = models.DateTimeField(null=True, blank=True, verbose_name='Время отметки')

    class Meta:
        db_table = 'api_attendance'
        verbose_name = 'Посещаемость'
        verbose_name_plural = 'Посещаемость'

    def __str__(self):
        return f"{self.client} - {self.training}"


class Payment(models.Model):
    """Payment model"""
    TYPE_CHOICES = [
        ('Cash', 'Наличные'),
        ('Card', 'Карта'),
        ('Transfer', 'Перевод')
    ]
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name='Клиент')
    membership = models.ForeignKey(Membership, on_delete=models.SET_NULL, null=True, verbose_name='Абонемент')
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Сумма')
    payment_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата платежа')
    payment_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='Тип оплаты')
    description = models.CharField(max_length=200, null=True, blank=True, verbose_name='Описание')

    class Meta:
        db_table = 'api_payment'
        verbose_name = 'Платеж'
        verbose_name_plural = 'Платежи'

    def clean(self):
        if self.amount <= 0:
            raise ValidationError('Сумма платежа должна быть больше нуля')

    def __str__(self):
        return f"{self.client} - {self.amount} руб."