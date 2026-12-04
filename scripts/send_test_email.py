# -*- coding: utf-8 -*-
"""Отправка тестового приветственного письма на указанные адреса (для проверки в Mail.ru, Яндекс.Почте, Gmail, mail-tester).

Пример:
  export AFISHA_SMTP_HOST=smtp.yandex.ru AFISHA_SMTP_PORT=465 \
         AFISHA_SMTP_USER=you@yandex.ru AFISHA_SMTP_PASSWORD='пароль приложения' \
         AFISHA_MAIL_FROM='Афиша мероприятий <you@yandex.ru>' AFISHA_SITE_URL=https://ваш-сайт
  python3 scripts/send_test_email.py адрес1@mail.ru адрес2@yandex.ru адрес3@gmail.com

Без AFISHA_SMTP_HOST письма сохраняются как .eml в data/outbox.
Подпись «Подписчик» подставляется автоматически; в базу ничего не записывается.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as site  # noqa: E402
import db  # noqa: E402


def main(addresses):
    if not addresses:
        sys.exit(__doc__)
    base = os.environ.get('AFISHA_SITE_URL', 'http://127.0.0.1:5000')
    events = db.search_events(date_from=dt.date.today().isoformat())[:3]
    with site.app.test_request_context('/', base_url=base):
        site.app.preprocess_request()   # заполняет g.user для контекстного процессора
        for addr in addresses:
            sub = {'name': 'Подписчик', 'email': addr, 'unsub_token': 'test-unsubscribe-token',
                   'consent_at': dt.datetime.now().isoformat(timespec='seconds')}
            where = site.send_letter('welcome', sub, events=events)
            print('%-32s -> %s' % (addr, where))


if __name__ == '__main__':
    main(sys.argv[1:])
