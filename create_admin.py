from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    # Vérifie si l'admin existe déjà
    if not User.query.filter_by(username='Vainqueur').first():
        admin = User(username='Vainqueur', email='admin@kairos.cd')
        admin.set_password('kairos') # À CHANGER
        db.session.add(admin)
        db.session.commit()
        print("Admin créé avec succès !")
    else:
        print("L'admin existe déjà.")