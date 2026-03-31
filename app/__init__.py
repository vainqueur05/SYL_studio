from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
import os

#initialisation des instances non liee a l'app
db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class = Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    #connexion aux extensions des instences de l'app
    db.init_app(app)
    login_manager.init_app(app)

    #configuration de redirection pour le @login_required
    login_manager.login_view = 'auth.login'
    login_manager.login_message = "veuillez vous connecter pour acceder ici"
    login_manager.login_message_category = "infos"

    #enregistrement des Blueprints
    from app.blueprints.admin.routes import admin_bp
    from app.blueprints.auth.routes import auth_bp
    from app.blueprints.main.routes import main_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(main_bp)

    #creation automatique des dossiers d'upload au demarrage
    with app.app_context():
        folders = ['services', 'equipe', 'portfolio']
        for folder in folders:
            path = os.path.join(app.config['UPLOAD_FOLDER'], folder)
            if not os.path.exists(path):
                os.makedirs(path)

    return app

