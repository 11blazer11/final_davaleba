from celery import shared_task
from django.core.mail import send_mail
import time

@shared_task
def send_welcome_email(email):

    send_mail(
        subject="Welcome",
        message="Thanks for registering!",
        from_email=['bebiashvili.dachi@gmail.com'],
        recipient_list=[email],
        fail_silently=False
    )

    return "Email sent"


@shared_task
def long_operation():

    time.sleep(30)

    return "Long operation completed"