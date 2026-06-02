from django.db import models
from users.models import CustomUser


class MailBox(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='mailbox')
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email

    @property
    def unread_count(self):
        return self.messages.filter(is_read=False).count()


class Message(models.Model):
    mailbox = models.ForeignKey(MailBox, on_delete=models.CASCADE, related_name='messages')
    from_email = models.CharField(max_length=200, default='noreply@vmail.com')
    from_name = models.CharField(max_length=200, default='ЖК Платформасы')
    subject = models.CharField(max_length=300)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    is_starred = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.mailbox.email} — {self.subject}"