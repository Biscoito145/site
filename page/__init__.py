from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from dotenv import load_dotenv
from pathlib import Path
import os


env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)




app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))

# Removidos os espaços de 'sqlite:///' e do nome do arquivo
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'projeto.db')
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY")



database = SQLAlchemy()
database.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = 'Por favor, faça login para acessar esta página.'
login_manager.login_message_category = 'danger' # Isso vincula ao seu CSS de erro

from page import routes

