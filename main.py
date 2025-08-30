from flask import Flask, redirect, url_for, session
from authlib.integrations.flask_client import OAuth
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
oauth = OAuth(app)

oauth.register(
    name='oidc',
    authority=os.environ.get("COGNITO_POOL_URL"),
    client_id=os.environ.get("COGNITO_CLIENT_ID"),
    client_secret=os.environ.get("COGNITO_CLIENT_SECRET"),
    server_metadata_url=f'{os.environ.get("COGNITO_POOL_URL")}/.well-known/openid-configuration',
    client_kwargs={'scope': 'phone openid email'}
)
@app.route('/')
def index():
    user = session.get('user')
    if user:
        return  f'Hello, {user["email"]}. <a href="/logout">Logout</a>'
    else:
        return f'Welcome! Please <a href="/login">Login</a>.'

@app.route('/login')
def login():
    return oauth.oidc.authorize_redirect(os.environ.get("REDIRECT_URI"))

@app.route('/authorize')
def authorize():
    token = oauth.oidc.authorize_access_token()
    user = token['userinfo']
    session['user'] = user
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)