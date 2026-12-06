import os

import requests
from flask import Flask, render_template, redirect, url_for, session, flash, request
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ['FLASK_SECRET_KEY']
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

@app.route('/index')
@app.route('/home')
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/feedback')
def feedback():
    if request.method == 'GET':
        current_user = None
        if 'user' in session:
            current_user = session['user']
        return render_template('feedback.html', current_user=current_user)
    elif request.method == 'POST':
        return redirect('feedback')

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
    token = yandex.authorize_access_token()
    
    # Использование access_token для запроса информации о пользователе
    resp = requests.get(
        'https://login.yandex.ru/info',
        params={'format': 'json'},
        headers={'Authorization': f'OAuth {token["access_token"]}'}
    )
    
    if resp.status_code == 200:
        user_info = resp.json()
        # Сохранение информации о пользователе в сессии для имитации входа
        session['user'] = user_info
        flash('Вы успешно авторизованы', category='success')
        return redirect('/feedback')
    else:
        flash('Ошибка авторизации', category='error')
        return f"Ошибка получения информации о пользователе: {resp.text}", 400

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Вы вышли из аккаунта', category='default')
    return redirect('/feedback')

@app.errorhandler(404)
def pageNotFound(error):
    return render_template('page404.html'), 404

if __name__ == '__main__':
    app.run(debug=False)