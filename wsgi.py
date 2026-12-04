# -*- coding: utf-8 -*-
"""Точка входа WSGI для хостинга (PythonAnywhere, Render и др.).

При первом запуске создаёт базу данных с демонстрационными данными.
"""
import os

import db

if not os.path.exists(db.DB_PATH):
    import seed
    seed.run()

from app import app as application  # noqa: E402  (имя application требует WSGI)
