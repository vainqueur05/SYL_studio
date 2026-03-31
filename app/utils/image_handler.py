import os
import time
from PIL import Image
from werkzeug.utils import secure_filename
from flask import current_app

def allowed_file(filename):
    """Vérifie si l'extension est autorisée (configurée dans config.py)"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

def process_and_save_image(file, folder, base_width=800):
    """
    Sécurise, Redimensionne et Compresse une image avant de l'enregistrer.
    - file : l'objet file de request.files
    - folder : le sous-dossier ('services', 'equipe', 'portfolio')
    - base_width : la largeur cible (800px par défaut pour un bon ratio qualité/poids)
    """
    if file and allowed_file(file.filename):
        # 1. Sécurisation du nom et unicité
        filename = f"{int(time.time())}_{secure_filename(file.filename)}"
        
        # 2. Construction du chemin de destination
        target_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)
            
        file_path = os.path.join(target_dir, filename)

        # 3. Traitement avec Pillow
        try:
            img = Image.open(file)
            
            # Conversion en RGB (nécessaire pour transformer des PNG ou WebP en JPEG si besoin)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # Calcul du ratio pour conserver les proportions
            w_percent = (base_width / float(img.size[0]))
            h_size = int((float(img.size[1]) * float(w_percent)))
            
            # Redimensionnement (LANCZOS est le filtre de plus haute qualité)
            img = img.resize((base_width, h_size), Image.Resampling.LANCZOS)
            
            # Sauvegarde avec compression (qualité 85% est le sweet spot)
            img.save(file_path, "JPEG", optimize=True, quality=85)
            
            return filename
        except Exception as e:
            print(f"Erreur Pillow : {e}")
            return None
            
    return None

def delete_image(filename, folder):
    """Supprime proprement un fichier du serveur"""
    if filename:
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], folder, filename)
        if os.path.exists(path):
            os.remove(path)