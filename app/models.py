from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

# ==========================================
# PHASE 1 : FONDATIONS & SYSTÈME SENTINEL
# ==========================================

class User(UserMixin, db.Model):
    """Modèle pour les administrateurs et le staff de SYL Studio"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='admin') # 'admin' ou 'staff'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    """Fonction requise par Flask-Login pour charger l'utilisateur en session"""
    return User.query.get(int(user_id))


class ApplicationLog(db.Model):
    """Le Système Sentinel : Historique intouchable des actions système"""
    __tablename__ = 'application_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True) # Qui a fait l'action ?
    action = db.Column(db.String(100), nullable=False) # Ex: "UPLOAD_PORTFOLIO", "DELETE_SERVICE"
    details = db.Column(db.Text, nullable=False) # Ex: "L'admin a supprimé l'image coupe_homme.jpg"
    ip_address = db.Column(db.String(50))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relation (Optionnelle, pour afficher le nom de l'admin dans le dashboard)
    user = db.relationship('User', backref=db.backref('logs', lazy=True))

    def __repr__(self):
        return f'<Log {self.action} at {self.timestamp}>'


# ==========================================
# PHASE 2 : MEDIA MANAGER (SERVICES, ÉQUIPE, PORTFOLIO)
# ==========================================

class Service(db.Model):
    """Catalogue des prestations proposées"""
    __tablename__ = 'services'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    duration = db.Column(db.Integer, nullable=False) # En minutes
    image_url = db.Column(db.String(255)) # Chemin de l'image (Règle d'or : juste le nom du fichier)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Service {self.name}>'


class MembreEquipe(db.Model):
    """Les experts coiffeurs/esthéticiens du studio"""
    __tablename__ = 'membres_equipe'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    specialite = db.Column(db.String(100)) # Ex: "Coloriste", "Barbier"
    bio = db.Column(db.Text)
    photo_profil = db.Column(db.String(255)) # Chemin vers l'image
    is_active = db.Column(db.Boolean, default=True)
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<MembreEquipe {self.nom}>'


class Coiffure(db.Model):
    """La galerie dynamique / Portfolio immersif"""
    __tablename__ = 'coiffures'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100))
    image_path = db.Column(db.String(255), nullable=False) # upload obligatoire ici
    categorie = db.Column(db.String(50)) # Ex: "Homme", "Femme", "Mariage"
    tags = db.Column(db.String(200)) # Mots-clés séparés par des virgules pour le filtrage
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True) # Permet de masquer une photo sans la supprimer

    def __repr__(self):
        return f'<Coiffure {self.titre}>'
    
class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    nom_client = db.Column(db.String(100), nullable=False)
    telephone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True) # Ajout de nullable=True pour plus de clarté
    
    # Clés étrangères (Colonnes SQL)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    expert_id = db.Column(db.Integer, db.ForeignKey('membres_equipe.id'), nullable=False)
    
    # --- LES RELATIONS (Le correctif pour r.service.name) ---
    # Ces lignes ne créent pas de colonnes en base de données, 
    # elles permettent à Python de "naviguer" entre les tables.
    service = db.relationship('Service', backref='reservations_list')
    expert = db.relationship('MembreEquipe', backref='reservations_list')
    # -------------------------------------------------------

    # Temps
    date_reservation = db.Column(db.Date, nullable=False)
    heure_debut = db.Column(db.Time, nullable=False)
    heure_fin = db.Column(db.Time, nullable=False)
    
    statut = db.Column(db.String(20), default='En attente')
    note = db.Column(db.Text, nullable=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Reservation {self.nom_client} - {self.date_reservation}>'
    

class Temoignage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom_client = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    note = db.Column(db.Integer, default=5) # Note sur 5
    is_public = db.Column(db.Boolean, default=False) # L'admin doit valider !
    date_post = db.Column(db.DateTime, default=datetime.utcnow)