from datetime import datetime, timedelta

def check_disponibilite(expert_id, date_res, heure_debut, duree_minutes):
    """
    Vérifie si un expert est libre sur un créneau donné.
    """
    from app.models import Reservation
    
    # Calcul de l'heure de fin prévue
    format_heure = "%H:%M"
    debut_dt = datetime.strptime(heure_debut, format_heure)
    fin_dt = debut_dt + timedelta(minutes=duree_minutes)
    
    heure_fin = fin_dt.time()
    heure_debut_time = debut_dt.time()

    # On cherche s'il existe une réservation qui chevauche ce créneau
    conflit = Reservation.query.filter(
        Reservation.expert_id == expert_id,
        Reservation.date_reservation == date_res,
        Reservation.statut != 'Annulé'
    ).filter(
        # Logique de chevauchement : (Debut1 < Fin2) ET (Fin1 > Debut2)
        Reservation.heure_debut < heure_fin,
        Reservation.heure_fin > heure_debut_time
    ).first()

    return conflit is None, heure_fin