import os
from datetime import timedelta

class Config:
    #Sécurite du project
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'KAIROS & CO'

    #configuration de la base de donnees
    SQLALCHEMY_DATABASE_URI = 'sqlite:///syl_studio.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    #gestion et configuration des uploads (phase 2)
    UPLOAD_FOLDER = os.path.join('app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024 #limite a 5Mo par fichier ( image )
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'} #format d'image

    #session
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=60)