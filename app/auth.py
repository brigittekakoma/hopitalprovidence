from flask import Blueprint,render_template,request,redirect,url_for,flash
from flask_login import login_user,logout_user,login_required
from flask import session
from . import db
from .models import AuditLog
from .models import User
auth_bp=Blueprint("auth",__name__)
@auth_bp.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=User.query.filter_by(username=request.form.get("username","").strip(),active=True).first()
        if u and u.check_password(request.form.get("password","")):
            session.clear()
            login_user(u, remember=False)
            session.permanent = True
            db.session.add(AuditLog(user_id=u.id, action="CONNEXION", entity="User", entity_id=str(u.id), details="Connexion réussie"))
            db.session.commit()
            return redirect(url_for("auth.change_password") if u.must_change_password else url_for("main.home"))
        flash("Identifiants incorrects.","danger")
    return render_template("login.html")
@auth_bp.post("/logout")
@login_required
def logout():
    if getattr(__import__("flask_login").current_user, "is_authenticated", False):
        db.session.add(AuditLog(user_id=__import__("flask_login").current_user.id, action="DECONNEXION", entity="User", entity_id=str(__import__("flask_login").current_user.id), details="Déconnexion"))
        db.session.commit()
    logout_user()
    session.clear()
    return redirect(url_for("auth.login"))

@auth_bp.route("/changer-mot-de-passe", methods=["GET", "POST"])
@login_required
def change_password():
    from flask_login import current_user
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirmation = request.form.get("confirmation", "")
        if not current_user.check_password(current_password):
            flash("Le mot de passe temporaire actuel est incorrect.", "danger")
        elif len(new_password) < 12:
            flash("Choisissez un mot de passe personnel d’au moins 12 caractères.", "danger")
        elif new_password != confirmation:
            flash("Les deux nouveaux mots de passe ne correspondent pas.", "danger")
        elif new_password == current_password:
            flash("Le nouveau mot de passe doit être différent du mot de passe temporaire.", "danger")
        else:
            current_user.set_password(new_password)
            current_user.must_change_password = False
            db.session.add(AuditLog(user_id=current_user.id, action="CHANGEMENT_MOT_DE_PASSE", entity="User", entity_id=str(current_user.id), details="Mot de passe temporaire remplacé à la première connexion"))
            db.session.commit()
            flash("Votre mot de passe personnel a été défini. Vous pouvez maintenant accéder à votre espace.", "success")
            return redirect(url_for("main.home"))
    return render_template("auth/change_password.html")
