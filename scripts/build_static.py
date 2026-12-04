# -*- coding: utf-8 -*-
"""Собирает статический снимок сайта для GitHub Pages (только чтение, без базы и сервера).

Запуск:  python3 scripts/build_static.py <папка> [базовый_путь]
Пример:  python3 scripts/build_static.py /tmp/afisha-pages /afisha
Динамические функции (фильтры, вход, «Пойду», подписка) в снимке отключены и заменены пояснением.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as site  # noqa: E402
import articles  # noqa: E402
import db  # noqa: E402

OUT = os.path.abspath(sys.argv[1])
BASE = (sys.argv[2] if len(sys.argv) > 2 else '/afisha').rstrip('/')
HOST = 'https://sanfmsk-jpg.github.io'

BANNER = ('<div style="background:#fff7e0;border-bottom:1px solid #ecd9a0;color:#5b4300;font:15px/1.4 system-ui,sans-serif;'
          'padding:10px 16px;text-align:center">Демонстрационная копия: страницы сохранены как статические. Фильтры, вход, '
          'отметка «Пойду» и подписка работают в полной версии (запуск описан в '
          '<a href="https://github.com/sanfmsk-jpg/afisha#readme">README</a>).</div>')
SCRIPT = '''<script>
(function () {
  var msg = 'В демонстрационной копии эта функция отключена. Полная версия запускается локально: см. README в репозитории.';
  document.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); alert(msg); }, true);
  document.addEventListener('click', function (e) {
    if (e.target.closest('.fav')) { e.preventDefault(); e.stopImmediatePropagation(); alert(msg); }
  }, true);
}());
</script>'''


def write(path, html):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    client = site.app.test_client()
    base_url = HOST + BASE + '/'
    ids = [r['id'] for r in db.query("SELECT id FROM events WHERE status = 'published' ORDER BY id")]
    pages = ['/', '/articles', '/privacy', '/login', '/register', '/subscribe']
    pages += ['/event/%d' % i for i in ids]
    pages += ['/articles/%s' % a['slug'] for a in articles.ARTICLES]
    for url in pages:
        r = client.get(url, base_url=base_url)
        if r.status_code != 200:
            sys.exit('%s -> %s' % (url, r.status_code))
        html = r.get_data(as_text=True)
        html = html.replace('<main', BANNER + '<main', 1).replace('</body>', SCRIPT + '</body>', 1)
        write(os.path.join(OUT, url.strip('/'), 'index.html') if url != '/' else os.path.join(OUT, 'index.html'), html)
    r = client.get('/нет-такой-страницы', base_url=base_url)
    write(os.path.join(OUT, '404.html'), r.get_data(as_text=True))
    shutil.copytree(os.path.join(site.app.root_path, 'static'), os.path.join(OUT, 'static'))
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    print('pages:', len(pages), '->', OUT)


if __name__ == '__main__':
    main()
