from functools import wraps
from flask import request
from flask_login import current_user
from app.models import ApplicationLog, db

def log_activity(action, details):
    """Fonction utilitaire pour enregistrer un log manuellement si besoin"""
    try:
        new_log = ApplicationLog(
            user_id=current_user.id if current_user.is_authenticated else None,
            action=action,
            details=details,
            ip_address=request.remote_addr
        )
        db.session.add(new_log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"ERREUR SENTINEL : Impossible d'enregistrer le log : {e}")

def log_action(action_name):
    """Décorateur pour automatiser les logs sur les routes admin"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # On laisse la fonction originale s'exécuter
            response = f(*args, **kwargs)
            
            # Si l'action est un succès (pas d'exception), on logue
            # On peut personnaliser le détail selon la route
            details = f"Action exécutée sur la route : {request.path}"
            
            # Pour les méthodes POST, on peut ajouter quel objet a été touché
            if request.method == 'POST':
                item_name = request.form.get('name') or request.form.get('nom') or "N/A"
                details = f"Entrée traitée : {item_name} | Chemin : {request.path}"

            log_activity(action_name, details)
            
            return response
        return decorated_function
    return decorator