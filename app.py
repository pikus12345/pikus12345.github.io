from datetime import datetime
import os
import sqlite3
import requests
from flask import Flask, render_template, redirect, url_for, session, flash, request, g
from werkzeug.middleware.proxy_fix import ProxyFix
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
# Доверяем X-Forwarded-Proto/Host от reverse proxy, чтобы redirect_uri был https
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
app.secret_key = os.environ['FLASK_SECRET_KEY']
app.config.update(dict(DATABASE=os.path.join(app.root_path, 'database.db')))
oauth = OAuth(app)

yandex = oauth.register(
    name='yandex',
    client_id=os.environ['YANDEX_CLIENT_ID'],
    client_secret=os.environ['YANDEX_CLIENT_SECRET'],
    access_token_url='https://oauth.yandex.ru/token',
    authorize_url='https://oauth.yandex.ru/authorize',
    api_base_url='https://login.yandex.ru/',
    client_kwargs={'scope': 'login:email login:info login:avatar'}, # Запрос email и базовой информации
)

def connect_db():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def create_db():
    db = connect_db()
    with app.open_resource('sq_db.sql', mode='r') as f:
        db.cursor().executescript(f.read())
    db.commit()
    db.close()

def get_db():
    if not hasattr(g, 'link_db'):
        g.link_db = connect_db()
    return g.link_db

def render_feedback(current_user):
    db = get_db()
    feedbacks = db.execute(
        'SELECT display_name, text, author_avatar, created_at FROM feedback ORDER BY created_at DESC' 
    ).fetchall()
    return render_template('feedback.html', current_user=current_user, feedbacks=feedbacks)

create_db()

@app.route('/index')
@app.route('/home')
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/feedback', methods=["POST", "GET"])
def feedback():
    current_user = None
    if 'user' in session:
        current_user = session['user']
    if request.method == 'GET':
        return render_feedback(current_user)
    elif request.method == 'POST':
        text = request.form.get('feedback', '').strip()
        user_id = (current_user or {}).get('id')
        if not current_user:
            flash('Войдите, чтобы оставить отзыв', 'error')
        elif not user_id:
            session.pop('user', None)
            flash('Сессия устарела. Войдите заново.', 'error')
        elif not text:
            flash('Отзыв не может быть пустым', 'error')
        else:
            db = get_db()
            db.execute('''
            INSERT INTO feedback (yandex_id, display_name, author_avatar, text, created_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(yandex_id) DO UPDATE SET
                   display_name=excluded.display_name,
                   author_avatar=excluded.author_avatar,
                   text=excluded.text,
                   created_at=excluded.created_at
            ''', 
            (user_id,
                current_user.get('display_name') or current_user.get('login') or 'Пользователь',
                current_user.get('default_avatar_id'), text,
                datetime.now().isoformat(timespec='seconds'))
            )
            db.commit()
            flash('Отзыв отправлен. Спасибо!', 'success')
        return redirect(url_for('feedback'))

@app.route('/auth')
def auth():
    return render_template('auth.html')

@app.route('/auth/yandex/')
def auth_yandex():
    # Перенаправление пользователя на страницу авторизации Yandex
    redirect_uri = url_for('authorize', _external=True)
    return yandex.authorize_redirect(redirect_uri)

@app.route('/auth/ya_callback')
def authorize():
    # Обработка callback: обмен code на token
    try:
        token = yandex.authorize_access_token()
    except Exception:
        app.logger.exception('Yandex token exchange failed')
        flash('Не удалось войти через Яндекс ID. Попробуйте ещё раз.', 'error')
        return redirect('/feedback')

    # Использование access_token для запроса информации о пользователе
    try:
        resp = requests.get(
            'https://login.yandex.ru/info',
            params={'format': 'json'},
            headers={'Authorization': f'OAuth {token["access_token"]}'},
            timeout=10
        )
        resp.raise_for_status()
        user_info = resp.json()
    except (requests.RequestException, ValueError):
        app.logger.exception('Yandex profile request failed')
        flash('Не удалось получить профиль Яндекса. Попробуйте ещё раз.', 'error')
        return redirect('/feedback')

    if not user_info.get('id'):
        app.logger.warning('Yandex profile without id, keys: %s', list(user_info.keys()))
        flash('Не удалось получить данные профиля Яндекса.', 'error')
        return redirect('/feedback')

    # Сохранение информации о пользователе в сессии для имитации входа
    session['user'] = user_info
    flash('Вы успешно авторизованы', category='success')
    return redirect('/feedback')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Вы вышли из аккаунта', category='default')
    return redirect('/feedback')

@app.errorhandler(404)
def pageNotFound(error):
    return render_template('page404.html'), 404

@app.teardown_appcontext
def close_db(error):
    db = g.pop('link_db', None)
    if db is not None:
        db.close()

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG') == '1')