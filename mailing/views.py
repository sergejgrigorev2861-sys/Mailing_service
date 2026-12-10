from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView
from django.utils import timezone
from .models import Mailing, Recipient, Message
from .services import send_mailing
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from .models import Attempt
from django.db.models import Count

def home(request):
    # Обновляем статусы всех рассылок перед подсчетом
    for mailing in Mailing.objects.all():
        mailing.update_status()

    if request.user.is_authenticated:
        # Если пользователь менеджер — показываем все рассылки
        if request.user.groups.filter(name='Менеджеры').exists():
            total_mailings = Mailing.objects.count()
            active_mailings = Mailing.objects.filter(
                start_time__lte=timezone.now(),
                end_time__gte=timezone.now(),
                status='Запущена'
            ).count()
            total_recipients = Recipient.objects.count()
        else:
            # Обычный пользователь видит только свои
            total_mailings = Mailing.objects.filter(owner=request.user).count()
            active_mailings = Mailing.objects.filter(
                owner=request.user,
                start_time__lte=timezone.now(),
                end_time__gte=timezone.now(),
                status='Запущена'
            ).count()
            total_recipients = Recipient.objects.filter(owner=request.user).count()
    else:
        # Анонимный пользователь видит нули
        total_mailings = 0
        active_mailings = 0
        total_recipients = 0

    context = {
        'total_mailings': total_mailings,
        'active_mailings': active_mailings,
        'total_recipients': total_recipients,
    }
    return render(request, 'mailing/home.html', context)

def start_mailing(request, mailing_id):
    result = send_mailing(mailing_id)
    messages.success(request, result)
    return redirect('/admin/mailing/mailing/')

class RecipientListView(LoginRequiredMixin, ListView):
    model = Recipient
    template_name = 'mailing/recipient_list.html'
    context_object_name = 'recipients'

    def get_queryset(self):
        # Если пользователь в группе "Менеджеры", показываем всех
        if self.request.user.groups.filter(name='Менеджеры').exists():
            return Recipient.objects.all()
        # Иначе — только свои
        return Recipient.objects.filter(owner=self.request.user)

class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = 'mailing/message_list.html'
    context_object_name = 'messages'

    def get_queryset(self):
        if self.request.user.groups.filter(name='Менеджеры').exists():
            return Message.objects.all()
        return Message.objects.filter(owner=self.request.user)

class MailingListView(LoginRequiredMixin, ListView):
    model = Mailing
    template_name = 'mailing/mailing_list.html'
    context_object_name = 'mailings'

    @method_decorator(cache_page(60 * 5))  # Кеш на 5 минут
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get_queryset(self):
        # Обновляем статусы всех рассылок перед выводом
        for mailing in Mailing.objects.all():
            mailing.update_status()

        if self.request.user.groups.filter(name='Менеджеры').exists():
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=self.request.user)

class StatisticsView(LoginRequiredMixin, TemplateView):
    template_name = 'mailing/statistics.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Получаем попытки для текущего пользователя (или все, если менеджер)
        if self.request.user.groups.filter(name='Менеджеры').exists():
            attempts = Attempt.objects.all()
        else:
            attempts = Attempt.objects.filter(mailing__owner=self.request.user)

        # Считаем статистику
        context['total_attempts'] = attempts.count()
        context['successful_attempts'] = attempts.filter(status='Успешно').count()
        context['failed_attempts'] = attempts.filter(status='Не успешно').count()
        context['total_messages_sent'] = attempts.filter(status='Успешно').count()  # кол-во отправленных сообщений

        return context
