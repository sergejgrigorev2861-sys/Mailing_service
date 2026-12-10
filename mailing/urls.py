from django.urls import path
from . import views

app_name = 'mailing'

urlpatterns = [
    path('', views.home, name='home'),
    path('start/<int:mailing_id>/', views.start_mailing, name='start_mailing'),
    path('recipients/', views.RecipientListView.as_view(), name='recipient_list'),
    path('messages/', views.MessageListView.as_view(), name='message_list'),
    path('mailings/', views.MailingListView.as_view(), name='mailing_list'),
    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
]
