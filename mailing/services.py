from django.core.mail import send_mail
from django.utils import timezone
from .models import Mailing, Attempt

def send_mailing(mailing_id):
    try:
        mailing = Mailing.objects.get(id=mailing_id)
    except Mailing.DoesNotExist:
        return "Рассылка не найдена."

    now = timezone.now()
    if not (mailing.start_time <= now <= mailing.end_time):
        return "Время рассылки не наступило или уже прошло."

    recipients = mailing.recipients.all()
    if not recipients:
        return "Нет получателей для этой рассылки."

    attempts_to_create = []

    for recipient in recipients:
        try:
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email='noreply@mailing.com',
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            attempts_to_create.append(
                Attempt(
                    status='Успешно',
                    server_response='Письмо отправлено',
                    mailing=mailing
                )
            )
        except Exception as e:
            attempts_to_create.append(
                Attempt(
                    status='Не успешно',
                    server_response=str(e),
                    mailing=mailing
                )
            )

    # Пакетное создание записей о попытках
    Attempt.objects.bulk_create(attempts_to_create)

    return "Рассылка завершена."
