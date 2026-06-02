from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import MailBox, Message


def get_or_create_mailbox(user):
    mailbox, created = MailBox.objects.get_or_create(
        user=user,
        defaults={'email': f'{user.username}@vmail.com'}
    )
    return mailbox


@login_required
def inbox(request):
    mailbox = get_or_create_mailbox(request.user)
    messages = mailbox.messages.all()
    unread_count = mailbox.unread_count
    return render(request, 'mail/inbox.html', {
        'mailbox': mailbox,
        'messages': messages,
        'unread_count': unread_count,
        'active_tab': 'inbox',
    })


@login_required
def message_detail(request, pk):
    mailbox = get_or_create_mailbox(request.user)
    message = get_object_or_404(Message, pk=pk, mailbox=mailbox)
    message.is_read = True
    message.save()
    messages = mailbox.messages.all()
    return render(request, 'mail/inbox.html', {
        'mailbox': mailbox,
        'messages': messages,
        'unread_count': mailbox.unread_count,
        'active_message': message,
        'active_tab': 'inbox',
    })


@login_required
def starred(request):
    mailbox = get_or_create_mailbox(request.user)
    messages = mailbox.messages.filter(is_starred=True)
    return render(request, 'mail/inbox.html', {
        'mailbox': mailbox,
        'messages': messages,
        'unread_count': mailbox.unread_count,
        'active_tab': 'starred',
    })


@login_required
def toggle_star(request, pk):
    mailbox = get_or_create_mailbox(request.user)
    message = get_object_or_404(Message, pk=pk, mailbox=mailbox)
    message.is_starred = not message.is_starred
    message.save()
    return JsonResponse({'starred': message.is_starred})


@login_required
def delete_message(request, pk):
    mailbox = get_or_create_mailbox(request.user)
    message = get_object_or_404(Message, pk=pk, mailbox=mailbox)
    message.delete()
    return redirect('mail:inbox')


@login_required
def mark_all_read(request):
    mailbox = get_or_create_mailbox(request.user)
    mailbox.messages.filter(is_read=False).update(is_read=True)
    return redirect('mail:inbox')


def send_mail_to_user(username, subject, body, from_name='ЖК Платформасы'):
    """
    Пайдаланушыға хат жіберу — басқа view-лардан шақырылады
    """
    try:
        from users.models import CustomUser
        user = CustomUser.objects.get(username=username)
        mailbox, _ = MailBox.objects.get_or_create(
            user=user,
            defaults={'email': f'{user.username}@vmail.com'}
        )
        Message.objects.create(
            mailbox=mailbox,
            from_email='noreply@vmail.com',
            from_name=from_name,
            subject=subject,
            body=body,
        )
        return True
    except Exception:
        return False