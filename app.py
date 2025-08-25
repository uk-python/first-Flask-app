from flask import Flask
from flask import render_template,request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime  
import pytz
from flask_login import UserMixin,LoginManager,login_user,logout_user,login_required
from werkzeug.security import generate_password_hash, check_password_hash
import os
from flask_bootstrap import Bootstrap

app = Flask(__name__) # Flaskアプリケーションのインスタンスを作成
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db' # SQLiteデータベースを設定
app.config['SECRET_KEY'] = os.urandom(24)
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
bootstrap = Bootstrap(app)

class Post(db.Model): #記事の形を決める
    id = db.Column(db.Integer, primary_key=True) # 記事の識別ID
    title = db.Column(db.String(50), nullable=False) # 記事のタイトル50文字以内　空欄はダメ
    body = db.Column(db.String(300), nullable=False) # 記事の内容300文字以内　空欄はダメ
    created_at = db.Column(db.DateTime, nullable=False,default=datetime.utcnow) # 記事の作成日時　空欄はダメ　デフォルトは現在時刻

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), nullable=False, unique=True) # ユーザー名30文字以内　空欄はダメ　被りはダメ
    password = db.Column(db.String(12), nullable=False) # パスワード12文字以内　空欄はダメ
    
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) # ユーザーIDからユーザーを取得

@app.route('/', methods=['GET','POST']) # 記事一覧画面
@login_required # ログインしているユーザーのみアクセス可能
def index():
    if request.method == 'GET': # ページを見るだけなら
        posts = Post.query.all() # データベースから全ての記事を取得
        return render_template('index.html', posts=posts) # index.htmlテンプレートに記事を渡して表示
    
@app.route('/signup', methods=['GET','POST']) # ユーザー登録画面
def signup():
    if request.method == 'POST': # フォームからデータが送信されたら
        username = request.form.get('username') # ユーザー名を取得
        password = request.form.get('password') # パスワードを取得
        user = User(username=username, password=generate_password_hash(password,method='pbkdf2:sha256'))   
        db.session.add(user) # データベースにユーザーを追加
        db.session.commit() # 変更を保存
        return redirect('/login') # ログイン画面にリダイレクト
    else: # GETリクエストなら
        return render_template('signup.html') # サインアップ画面を表示

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST': # フォームからデータが送信されたら
        username = request.form.get('username') # ユーザー名を取得
        password = request.form.get('password') # パスワードを取得
        user = User.query.filter_by(username=username).first() # ユーザー名からユーザーを取得
        if user and check_password_hash(user.password, password): # ユーザーが存在し、パスワードが正しい場合
            login_user(user) # ログイン処理
            return redirect('/') # トップページにリダイレクト
    return render_template('login.html') # ログイン画面を表示

@app.route('/logout') # ログアウト処理
@login_required # ログインしているユーザーのみアクセス可能
def logout():
    logout_user() # ログアウト処理
    return redirect('/login') # ログイン画面にリダイレクト

@app.route('/create', methods=['GET', 'POST']) # ★新規作成画面★
@login_required # ログインしているユーザーのみアクセス可能
# ブラウザから'/create'にアクセスされたら、この関数が動く
def create():
    if request.method == 'POST': # フォームからデータが送信されたら
        # フォームからタイトルと本文を取得
        title = request.form.get('title') 
        body = request.form.get('body')
        post = Post(title=title, body=body) # 新しい記事を作成
        db.session.add(post) # データベースに記事を追加
        db.session.commit() # 変更を保存
        return redirect('/') # トップページに戻る
    else: # GETリクエストなら
        return render_template('create.html') # 新規作成画面を表示

@app.route('/update/<int:id>', methods=['GET', 'POST']) # ★記事更新画面★
@login_required # ログインしているユーザーのみアクセス可能
# ブラウザから'/update/<id>'にアクセスされたら、この関数が動く
# # <int:id>は、URLの「1」のような番号を自動で受け取るためのもの
def update(id): # 記事のIDを受け取る
    post = Post.query.get(id) # データベースから指定されたIDの記事を取得
    if request.method == 'POST': # フォームからデータが送信されたら
        # フォームからタイトルと本文を取得
        post.title = request.form.get('title')
        post.body = request.form.get('body')
        db.session.commit() # 変更を保存
        return redirect('/') # トップページに戻る
    else: # GETリクエストなら
        return render_template('update.html', post=post) # 更新画面を表示
    
@app.route('/delete/<int:id>', methods=['POST']) # ★記事削除★
@login_required # ログインしているユーザーのみアクセス可能
def delete(id):
    post = Post.query.get(id) # データベースから指定されたIDの記事を取得
    db.session.delete(post) # 記事を削除
    db.session.commit() # 変更を保存
    return redirect('/') # トップページに戻る

if __name__ == '__main__': # アプリケーションを実行
    app.run(debug=True) # デバッグモードで実行