from app.models import Service, MembreEquipe, Coiffure, Temoignage
from flask import Blueprint,render_template,request,redirect,flash,url_for
from app import db


# ON DÉFINIT LE BLUEPRINT ICI
main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    services = Service.query.all()
    experts = MembreEquipe.query.all()
    portfolio = Coiffure.query.filter_by(is_active=True).limit(6).all()
    # On n'affiche que les avis validés par l'admin
    avis = Temoignage.query.filter_by(is_public=True).order_by(Temoignage.date_post.desc()).all()
    
    return render_template('main/index.html', 
                           services=services, 
                           experts=experts, 
                           portfolio=portfolio,
                           avis=avis)

@main_bp.route('/laisser-avis', methods=['POST'])
def laisser_avis():
    nom = request.form.get('nom')
    message = request.form.get('message')
    note = request.form.get('note')
    
    nouveau_temoignage = Temoignage(nom_client=nom, message=message, note=note)
    db.session.add(nouveau_temoignage)
    db.session.commit()
    
    flash("Merci ! Votre avis est en cours de modération.", "success")
    return redirect(url_for('main.index'))

from app.models import Reservation
from datetime import datetime

@main_bp.route('/booking/success')
def booking_success():
    return render_template('main/booking_success.html')

from datetime import datetime, timedelta
from flask import request, flash, redirect, url_for
from app import db
from app.models import Reservation, Service

@main_bp.route('/reserver', methods=['POST'])
def reserver():
    # 1. Récupération des données du formulaire
    nom = request.form.get('nom')
    telephone = request.form.get('telephone')
    service_id = request.form.get('service_id')
    expert_id = request.form.get('expert_id')
    date_str = request.form.get('date')
    heure_str = request.form.get('heure')

    try:
        # 2. Récupération des infos du service pour avoir sa durée
        service = Service.query.get(service_id)
        if not service:
            flash("Service introuvable.", "danger")
            return redirect(url_for('main.booking_page'))

        # 3. Conversions des dates et heures
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        heure_debut_dt = datetime.strptime(heure_str, '%H:%M')
        
        # 4. Calcul automatique de l'heure de fin
        # On ajoute la durée du service (ex: 30, 60 min) à l'heure de début
        heure_fin_dt = heure_debut_dt + timedelta(minutes=service.duration)

        # 5. Création de l'objet de réservation
        nouvelle_res = Reservation(
            nom_client=nom,
            telephone=telephone,
            service_id=service_id,
            expert_id=expert_id,
            date_reservation=date_obj,
            heure_debut=heure_debut_dt.time(),
            heure_fin=heure_fin_dt.time(), # L'heure de fin calculée est ici !
            statut='En attente'
        )
        
        # 6. Enregistrement en base de données
        db.session.add(nouvelle_res)
        db.session.commit()
        
        flash("Votre demande a été envoyée ! Nous vous contacterons sur WhatsApp.", "success")
        return redirect(url_for('main.booking_success'))

    except Exception as e:
        db.session.rollback()
        print(f"Erreur Réservation: {e}")
        flash("Une erreur technique est survenue. Veuillez réessayer.", "danger")
        return redirect(url_for('main.booking_success'))
    
    
from flask import render_template, request, redirect, url_for, flash
from app.models import Service, MembreEquipe, Reservation
from datetime import date

@main_bp.route('/booking')
def booking_page():
    services = Service.query.all()
    experts = MembreEquipe.query.all()
    today = date.today().isoformat() # Pour le 'min' de l'input date
    return render_template('main/booking.html', 
                           services=services, 
                           experts=experts, 
                           today=today)