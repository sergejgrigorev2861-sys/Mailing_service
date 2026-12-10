from django.contrib import admin
from .models import Recipient, Message, Mailing, Attempt
from .services import send_mailing
from django.contrib import messages


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'full_name')
    search_fields = ('email', 'full_name')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'subject')
    search_fields = ('subject', 'body')


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ('id', 'start_time', 'end_time', 'status', 'message')
    list_filter = ('status',)
    search_fields = ('message__subject',)

    # Добавляем кастомное действие
    actions = ['start_mailing_action']

    def start_mailing_action(self, request, queryset):
        for mailing in queryset:
            result = send_mailing(mailing.id)
            self.message_user(request, f'Рассылка {mailing.id}: {result}', messages.SUCCESS)

    start_mailing_action.short_description = "Запустить выбранные рассылки"


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('id', 'attempt_time', 'status', 'mailing')
    list_filter = ('status',)
