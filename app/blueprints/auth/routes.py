from flask import render_template, request, redirect, url_for, flash,Blueprint
from flask_login import login_user, logout_user, login_required
from app.models import User

# ON DÉFINIT LE BLUEPRINT ICI
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash("Connexion réussie. Bienvenue, Chef.", "success")
            return redirect(url_for('admin.dashboard'))
        
        flash("Identifiants incorrects ou compte inactif.", "danger")
        
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for('auth.login'))