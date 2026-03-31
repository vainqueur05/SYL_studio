from flask_login import login_required
from app.models import Service, MembreEquipe, Coiffure, ApplicationLog
from flask import render_template, request, redirect, url_for, flash,Blueprint
from app import db
from app.models import Service
from app.utils.image_handler import process_and_save_image
from app.utils.logger import log_action

# ON DÉFINIT LE BLUEPRINT ICI
admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    # 1. Récupération des statistiques rapides
    stats = {
        'services': Service.query.count(),
        'equipe': MembreEquipe.query.count(),
        'portfolio': Coiffure.query.count(),
        'logs_count': ApplicationLog.query.count()
    }
    
    # 2. Récupération des 10 derniers logs Sentinel (triés par date)
    recent_logs = ApplicationLog.query.order_by(ApplicationLog.timestamp.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html', stats=stats, logs=recent_logs)

@admin_bp.route('/services')
@login_required
def manage_services():
    services = Service.query.all()
    return render_template('admin/services/index.html', services=services)

@admin_bp.route('/services/add', methods=['GET', 'POST'])
@login_required
@log_action("AJOUT_SERVICE")
def add_service():
    if request.method == 'POST':
        name = request.form.get('name')
        category = request.form.get('category')
        price = float(request.form.get('price'))
        duration = int(request.form.get('duration'))
        description = request.form.get('description')
        
        # Gestion de l'image
        file = request.files.get('service_image')
        # On utilise notre utilitaire (dossier 'services', largeur 800px)
        image_filename = process_and_save_image(file, folder='services')
        
        new_service = Service(
            name=name,
            category=category,
            price=price,
            duration=duration,
            description=description,
            image_url=image_filename # On stocke juste le nom du fichier
        )
        
        db.session.add(new_service)
        db.session.commit()
        
        flash(f"Le service '{name}' a été ajouté avec succès !", "success")
        return redirect(url_for('admin.manage_services'))
        
    return render_template('admin/services/add.html')

from app.utils.image_handler import delete_image # Assure-toi de l'importer

@admin_bp.route('/services/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@log_action("MODIFICATION_SERVICE")
def edit_service(id):
    service = Service.query.get_or_404(id)
    if request.method == 'POST':
        service.name = request.form.get('name')
        service.category = request.form.get('category')
        service.price = float(request.form.get('price'))
        service.duration = int(request.form.get('duration'))
        service.description = request.form.get('description')
        
        # Gestion d'une nouvelle image optionnelle
        file = request.files.get('service_image')
        if file and file.filename != '':
            # 1. Supprimer l'ancienne image physiquement
            if service.image_url:
                delete_image(service.image_url, folder='services')
            
            # 2. Traiter et enregistrer la nouvelle
            service.image_url = process_and_save_image(file, folder='services')
        
        db.session.commit()
        flash(f"Service '{service.name}' mis à jour !", "success")
        return redirect(url_for('admin.manage_services'))
        
    return render_template('admin/services/edit.html', service=service)

@admin_bp.route('/services/delete/<int:id>', methods=['POST'])
@login_required
@log_action("SUPPRESSION_SERVICE")
def delete_service(id):
    service = Service.query.get_or_404(id)
    
    # Nettoyage du fichier image sur le disque
    if service.image_url:
        delete_image(service.image_url, folder='services')
        
    db.session.delete(service)
    db.session.commit()
    flash("Service supprimé définitivement.", "warning")
    return redirect(url_for('admin.manage_services'))


from app.models import MembreEquipe

@admin_bp.route('/equipe')
@login_required
def manage_equipe():
    membres = MembreEquipe.query.all()
    return render_template('admin/equipe/index.html', membres=membres)

@admin_bp.route('/equipe/add', methods=['GET', 'POST'])
@login_required
@log_action("AJOUT_MEMBRE_EQUIPE")
def add_membre():
    if request.method == 'POST':
        nom = request.form.get('nom')
        specialite = request.form.get('specialite')
        bio = request.form.get('bio')
        
        file = request.files.get('photo_profil')
        # On redimensionne à 600px (format portrait/carré suffisant pour le staff)
        image_filename = process_and_save_image(file, folder='equipe', base_width=600)
        
        nouveau = MembreEquipe(
            nom=nom,
            specialite=specialite,
            bio=bio,
            photo_profil=image_filename
        )
        db.session.add(nouveau)
        db.session.commit()
        
        flash(f"L'expert {nom} a rejoint l'équipe SYL.", "success")
        return redirect(url_for('admin.manage_equipe'))
        
    return render_template('admin/equipe/add.html')

@admin_bp.route('/equipe/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@log_action("MODIFICATION_MEMBRE_EQUIPE")
def edit_membre(id):
    membre = MembreEquipe.query.get_or_404(id)
    if request.method == 'POST':
        membre.nom = request.form.get('nom')
        membre.specialite = request.form.get('specialite')
        membre.bio = request.form.get('bio')
        
        file = request.files.get('photo_profil')
        if file and file.filename != '':
            if membre.photo_profil:
                delete_image(membre.photo_profil, folder='equipe')
            membre.photo_profil = process_and_save_image(file, folder='equipe', base_width=600)
            
        db.session.commit()
        flash(f"Profil de {membre.nom} mis à jour.", "success")
        return redirect(url_for('admin.manage_equipe'))
        
    return render_template('admin/equipe/edit.html', membre=membre)

@admin_bp.route('/equipe/delete/<int:id>', methods=['POST'])
@login_required
@log_action("SUPPRESSION_MEMBRE_EQUIPE")
def delete_membre(id):
    membre = MembreEquipe.query.get_or_404(id)
    if membre.photo_profil:
        delete_image(membre.photo_profil, folder='equipe')
    db.session.delete(membre)
    db.session.commit()
    flash("Membre retiré de l'équipe.", "warning")
    return redirect(url_for('admin.manage_equipe'))


from app.models import Coiffure

@admin_bp.route('/portfolio')
@login_required
def manage_portfolio():
    realisations = Coiffure.query.order_by(Coiffure.date_ajout.desc()).all()
    return render_template('admin/portfolio/index.html', realisations=realisations)

@admin_bp.route('/portfolio/add', methods=['GET', 'POST'])
@login_required
@log_action("AJOUT_PORTFOLIO")
def add_portfolio():
    if request.method == 'POST':
        titre = request.form.get('titre')
        categorie = request.form.get('categorie')
        
        file = request.files.get('image')
        # On utilise le dossier 'portfolio' et une largeur plus grande pour la qualité
        image_filename = process_and_save_image(file, folder='portfolio', base_width=1000)
        
        if image_filename:
            nouvelle_photo = Coiffure(
                titre=titre,
                categorie=categorie,
                image_path=image_filename
            )
            db.session.add(nouvelle_photo)
            db.session.commit()
            flash("Nouvelle réalisation ajoutée au portfolio !", "success")
            return redirect(url_for('admin.manage_portfolio'))
        
        flash("Erreur lors de l'upload de l'image.", "danger")
        
    return render_template('admin/portfolio/add.html')

@admin_bp.route('/portfolio/delete/<int:id>', methods=['POST'])
@login_required
@log_action("SUPPRESSION_PORTFOLIO")
def delete_portfolio(id):
    photo = Coiffure.query.get_or_404(id)
    if photo.image_path:
        delete_image(photo.image_path, folder='portfolio')
    db.session.delete(photo)
    db.session.commit()
    flash("Réalisation retirée du portfolio.", "warning")
    return redirect(url_for('admin.manage_portfolio'))


from app.models import Reservation
from datetime import date

@admin_bp.route('/reservations')
@login_required
def manage_reservations():
    # On récupère toutes les réservations, les plus récentes en premier
    reservations = Reservation.query.order_by(Reservation.date_reservation.desc(), Reservation.heure_debut.desc()).all()
    today = date.today()
    return render_template('admin/reservations/index.html', reservations=reservations, today=today)

@admin_bp.route('/reservations/update/<int:id>/<string:nouveau_statut>')
@login_required
@log_action("UPDATE_STATUT_RESERVATION")
def update_reservation_status(id, nouveau_statut):
    res = Reservation.query.get_or_404(id)
    res.statut = nouveau_statut
    db.session.commit()
    flash(f"Rendez-vous de {res.nom_client} mis à jour : {nouveau_statut}", "info")
    return redirect(url_for('admin.manage_reservations'))

from app.models import Temoignage

@admin_bp.route('/temoignages')
@login_required
def manage_temoignages():
    # On affiche les non-publiés en premier pour que l'admin les voit vite
    tous_les_avis = Temoignage.query.order_by(Temoignage.is_public.asc(), Temoignage.date_post.desc()).all()
    return render_template('admin/temoignages/index.html', avis=tous_les_avis)

@admin_bp.route('/temoignages/toggle/<int:id>')
@login_required
@log_action("MODERATION_AVIS")
def toggle_avis(id):
    avis = Temoignage.query.get_or_404(id)
    avis.is_public = not avis.is_public  # Inverse l'état (publié <-> caché)
    db.session.commit()
    etat = "publié" if avis.is_public else "masqué"
    flash(f"Le témoignage de {avis.nom_client} est désormais {etat}.", "info")
    return redirect(url_for('admin.manage_temoignages'))

@admin_bp.route('/temoignages/delete/<int:id>', methods=['POST'])
@login_required
@log_action("SUPPRESSION_AVIS")
def delete_avis(id):
    avis = Temoignage.query.get_or_404(id)
    db.session.delete(avis)
    db.session.commit()
    flash("Témoignage supprimé définitivement.", "warning")
    return redirect(url_for('admin.manage_temoignages'))