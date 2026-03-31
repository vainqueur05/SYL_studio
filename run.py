from app import create_app, db
# On importe les modèles ICI pour que SQLAlchemy les détecte
from app.models import User, ApplicationLog, Service, MembreEquipe, Coiffure

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Base de données et tables créées avec succès !")
    
    app.run(debug=True, port=5000)