# -*- coding: utf-8 -*-
"""Отправка писем. Если SMTP не настроен, письмо сохраняется файлом .eml в data/outbox (режим разработки).

Настройка SMTP через переменные окружения: AFISHA_SMTP_HOST, AFISHA_SMTP_PORT (465 – SSL, иначе STARTTLS),
AFISHA_SMTP_USER, AFISHA_SMTP_PASSWORD, AFISHA_MAIL_FROM («Афиша мероприятий <адрес>»).
"""
import os
import re
import smtplib
import ssl
import time
from email.message import EmailMessage
from email.utils import formataddr, make_msgid, formatdate

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTBOX = os.path.join(BASE_DIR, 'data', 'outbox')


def build_message(to, subject, html, text, unsubscribe_url=None, mail_from=None):
    """Собирает письмо multipart/alternative: текстовая и HTML-версии, заголовки List-Unsubscribe."""
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = mail_from or os.environ.get('AFISHA_MAIL_FROM') or formataddr(('Афиша мероприятий', 'hello@afisha.example'))
    msg['To'] = to
    msg['Date'] = formatdate(localtime=True)
    msg['Message-ID'] = make_msgid(domain='afisha.example')
    if unsubscribe_url:
        msg['List-Unsubscribe'] = '<%s>' % unsubscribe_url
        msg['List-Unsubscribe-Post'] = 'List-Unsubscribe=One-Click'
    msg.set_content(text)
    msg.add_alternative(html, subtype='html')
    return msg


def send(msg):
    """Отправляет письмо; возвращает 'smtp' или путь к сохранённому файлу."""
    host = os.environ.get('AFISHA_SMTP_HOST')
    if host:
        port = int(os.environ.get('AFISHA_SMTP_PORT', '465'))
        user, pwd = os.environ.get('AFISHA_SMTP_USER'), os.environ.get('AFISHA_SMTP_PASSWORD')
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=ssl.create_default_context(), timeout=30) as s:
                if user: s.login(user, pwd)
                s.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=30) as s:
                s.starttls(context=ssl.create_default_context())
                if user: s.login(user, pwd)
                s.send_message(msg)
        return 'smtp'
    os.makedirs(OUTBOX, exist_ok=True)
    safe = re.sub(r'[^a-z0-9]+', '_', msg['To'].lower())
    path = os.path.join(OUTBOX, '%d_%s.eml' % (int(time.time() * 1000), safe))
    with open(path, 'wb') as f:
        f.write(bytes(msg))
    return path
