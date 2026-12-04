# Публикация на PythonAnywhere (бесплатный тариф)

Площадка выбрана в разделе 2.5 курсового проекта: поддерживает Python/WSGI и SQLite.

1. Зарегистрируйтесь на https://www.pythonanywhere.com (логин станет частью адреса:
   `ЛОГИН.pythonanywhere.com`).
2. Откройте вкладку **Consoles → Bash** и выполните:
   ```
   git clone https://github.com/sanfmsk-jpg/afisha.git
   cd afisha
   pip3 install --user -r requirements.txt
   ```
3. Вкладка **Web → Add a new web app → Manual configuration** (Python 3.10 или новее).
4. В разделе **Code** укажите **Source code** `/home/ЛОГИН/afisha`.
5. Откройте файл WSGI configuration file и замените его содержимое на:
   ```python
   import sys
   sys.path.insert(0, '/home/ЛОГИН/afisha')
   from wsgi import application
   ```
6. Добавьте переменные окружения в этом же файле (до импорта), например:
   ```python
   import os
   os.environ['AFISHA_SECRET'] = 'длинная-случайная-строка'
   os.environ['AFISHA_YM_ID'] = 'НОМЕР_СЧЁТЧИКА_МЕТРИКИ'   # необязательно
   ```
7. Нажмите **Reload**. Сайт откроется по адресу `https://ЛОГИН.pythonanywhere.com`.

Обновление после новых коммитов: в Bash-консоли `cd afisha && git pull`, затем **Reload**.
