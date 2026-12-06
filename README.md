# pikus12345.github.io

Персональный сайт-портфолио Вадима Абдулина — Junior Unity-разработчика и студента СПбГУ (Программная инженерия).

🔗 **Живая версия:** [https://pikus12345.online](https://pikus12345.online)

## О чём сайт

- **О себе** — краткая информация и стек: Unity, VContainer, MVC, YG2.
- **Проекты** — «Сердце Урала», Inquisitor, Blind Heart со ссылками на Steam, itch.io и страницу игры.
- **Увлечения** — музыка, кофе, психология.
- **Отзывы** — гости могут читать отзывы, а авторизованные через Яндекс ID пользователи — оставлять их.
- **Контакты** — Telegram, почта, GitHub.

## Технологии

| Что | Где используется |
| --- | --- |
| [Flask](https://flask.palletsprojects.com/) | `app.py` — маршруты, сессии, шаблоны |
| [Bootstrap 5.3](https://getbootstrap.com/) | локальные CSS/JS в `static/` |
| SQLite | `database.db` — хранение отзывов, схема в `sq_db.sql` |
| [Authlib](https://authlib.org/) | OAuth-авторизация через Яндекс ID |
| Gunicorn | запуск приложения на сервере (`start.sh`) |
| Python 3 | рантайм приложения |

Сайт рендерится на сервере через Jinja2-шаблоны, сборка фронтенда не требуется.

## Структура проекта

```
.
├── app.py              # Flask-приложение: маршруты, БД, Yandex OAuth
├── sq_db.sql           # схема таблицы отзывов
├── database.db         # SQLite-база (создаётся автоматически)
├── requirements.txt    # зависимости Python
├── start.sh            # запуск через gunicorn на 127.0.0.1:8000
├── .env.example        # пример переменных окружения
├── templates/
│   ├── base.html       # общий каркас: навбар, тосты, подвал
│   ├── index.html      # главная страница
│   ├── feedback.html   # список и отправка отзывов
│   ├── auth.html       # вход через Яндекс ID
│   └── page404.html    # страница 404
├── static/
│   ├── css/            # bootstrap.min.css, custom.css
│   ├── js/             # bootstrap.bundle.min.js
│   └── images/         # логотипы, фото, favicon
└── LICENSE             # MIT
```

## Переменные окружения

Секреты хранятся в `.env` (в репозиторий не попадает). Скопируйте пример и заполните значения:

```bash
cp .env.example .env
```

| Переменная | Назначение |
| --- | --- |
| `FLASK_SECRET_KEY` | ключ подписи сессий Flask |
| `YANDEX_CLIENT_ID` | Client ID приложения Яндекс ID |
| `YANDEX_CLIENT_SECRET` | Client Secret приложения Яндекс ID |

Ключ сессии можно сгенерировать так:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Для OAuth-приложения на [oauth.yandex.ru](https://oauth.yandex.ru/) в качестве Redirect URI нужно указать адрес вида `https://<домен>/auth/ya_callback`.

## Локальный запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # и заполнить значения
python app.py
```

Приложение будет доступно по адресу <http://127.0.0.1:5000>. Для режима отладки установите `FLASK_DEBUG=1`.

База `database.db` и таблица `feedback` создаются автоматически при старте приложения.

## Маршруты

| Маршрут | Описание |
| --- | --- |
| `/`, `/home`, `/index` | главная страница |
| `/feedback` | список отзывов и форма отправки (POST) |
| `/auth/yandex/` | начало авторизации через Яндекс ID |
| `/auth/ya_callback` | callback OAuth, сохранение профиля в сессии |
| `/logout` | выход из аккаунта |

Оставить отзыв может только авторизованный пользователь — один отзыв на аккаунт (повторная отправка обновляет предыдущий).

## Публикация

Приложение запускается через Gunicorn:

```bash
./start.sh
```

Скрипт поднимает 4 воркера на `127.0.0.1:8000`; наружу сайт обычно отдаётся через reverse proxy (nginx) с HTTPS. `ProxyFix` в `app.py` учитывает заголовки `X-Forwarded-Proto`/`X-Forwarded-Host`, чтобы OAuth-redirect формировался с `https`.

Обновление сайта:

```bash
git add .
git commit -m "Обновление сайта"
git push
```

> Репозиторий исторически называется `pikus12345.github.io`, но сайт — серверное Flask-приложение, поэтому ему требуется Python-хостинг, а не статический GitHub Pages.

## Лицензия

Проект распространяется под лицензией [MIT](LICENSE).
