from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import *


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin"""
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Role', {'fields': ('role', 'trainer')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'role', 'is_staff', 'is_active'),
        }),
    )
    search_fields = ('username', 'email')
    ordering = ('username',)


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    """Trainer admin"""
    list_display = ('surname', 'name', 'specialization', 'phone')
    search_fields = ('surname', 'name', 'phone')
    list_filter = ('specialization',)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    """Client admin"""
    list_display = ('surname', 'name', 'phone', 'email', 'registration_date')
    search_fields = ('surname', 'name', 'phone', 'email')
    list_filter = ('registration_date',)
    date_hierarchy = 'registration_date'


@admin.register(MembershipType)
class MembershipTypeAdmin(admin.ModelAdmin):
    """Membership type admin"""
    list_display = ('name', 'duration_days', 'price')
    search_fields = ('name',)
    list_filter = ('duration_days',)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    """Membership admin"""
    list_display = ('client', 'type', 'start_date', 'end_date', 'status')
    list_filter = ('status', 'type')
    search_fields = ('client__surname', 'client__name')
    date_hierarchy = 'start_date'


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    """Hall admin"""
    list_display = ('name', 'capacity')
    search_fields = ('name',)


@admin.register(Training)
class TrainingAdmin(admin.ModelAdmin):
    """Training admin"""
    list_display = ('date_time', 'trainer', 'training_type', 'hall', 'status', 'max_clients')
    list_filter = ('status', 'trainer', 'hall')
    search_fields = ('trainer__surname', 'training_type__name')
    date_hierarchy = 'date_time'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Attendance admin"""
    list_display = ('client', 'training', 'status', 'is_present', 'check_in_time')
    list_filter = ('status', 'is_present')
    search_fields = ('client__surname', 'client__name')
    date_hierarchy = 'check_in_time'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Payment admin"""
    list_display = ('client', 'amount', 'payment_type', 'payment_date', 'membership')
    list_filter = ('payment_type', 'payment_date')
    search_fields = ('client__surname', 'client__name')
    date_hierarchy = 'payment_date'