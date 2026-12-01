# ============================================================
#  app.py  —  Application Flask principale
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models.models import db, User, Semestre, BlocCompetence, CompetenceAC, NIVEAUX
from config import Config, STUDENT

app = Flask(__name__, static_folder="assets")
app.config.from_object(Config)

# --- Initialisation extensions ---
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message = "Connecte-toi pour accéder à cette page."

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ============================================================
#  Initialisation BDD + données par défaut
# ============================================================
def seed_database():
    """Insère les données BUT Informatique si la BDD est vide."""
    if Semestre.query.first():
        return  # déjà initialisé

    semestres_data = [
        {
            "code": "S1", "nom": "Semestre 1",
            "blocs": [
                {"code": "B1", "nom": "Réaliser un développement d'application",
                 "competences": [
                     ("AC1.1", "Implémenter des conceptions simples"),
                     ("AC1.2", "Élaborer des conceptions simples"),
                     ("AC1.3", "Faire des essais et évaluer leurs résultats"),
                     ("AC1.4", "Développer des interfaces utilisateurs"),
                 ]},
                {"code": "B2", "nom": "Optimiser des applications",
                 "competences": [
                     ("AC2.1", "Analyser un problème avec méthode"),
                     ("AC2.2", "Comparer des algorithmes pour des problèmes classiques"),
                     ("AC2.3", "Formaliser et mettre en œuvre des outils mathématiques"),
                 ]},
                {"code": "B3", "nom": "Administrer des systèmes informatiques",
                 "competences": [
                     ("AC3.1", "Utiliser un système GNU/Linux en ligne de commande"),
                     ("AC3.2", "Installer et configurer un système d'exploitation"),
                     ("AC3.3", "Configurer un poste de travail"),
                 ]},
                {"code": "B4", "nom": "Gérer des données de l'information",
                 "competences": [
                     ("AC4.1", "Mettre à jour et interroger une base de données"),
                     ("AC4.2", "Visualiser des données"),
                     ("AC4.3", "Concevoir une base de données"),
                 ]},
                {"code": "B5", "nom": "Conduire un projet",
                 "competences": [
                     ("AC5.1", "Identifier les besoins du client et les contraintes"),
                     ("AC5.2", "Définir et mettre en œuvre une démarche de suivi de projet"),
                 ]},
                {"code": "B6", "nom": "Travailler dans une équipe informatique",
                 "competences": [
                     ("AC6.1", "Appréhender l'écosystème numérique"),
                     ("AC6.2", "Découvrir les aptitudes requises selon les différents secteurs"),
                     ("AC6.3", "Identifier les statuts, les fonctions et les rôles dans une équipe"),
                 ]},
            ]
        },
        {
            "code": "S2", "nom": "Semestre 2",
            "blocs": [
                {"code": "B1", "nom": "Réaliser un développement d'application",
                 "competences": [
                     ("AC1.1", "Partir des exigences et aller jusqu'à une application complète"),
                     ("AC1.2", "Appliquer des principes d'accessibilité et d'ergonomie"),
                     ("AC1.3", "Adopter de bonnes pratiques de conception et de programmation"),
                 ]},
                {"code": "B2", "nom": "Optimiser des applications",
                 "competences": [
                     ("AC2.1", "Choisir des structures de données complexes adaptées au problème"),
                     ("AC2.2", "Utiliser des techniques algorithmiques adaptées"),
                 ]},
                {"code": "B4", "nom": "Gérer des données de l'information",
                 "competences": [
                     ("AC4.1", "Exploiter une base de données relationnelle"),
                     ("AC4.2", "Concevoir une base de données relationnelle"),
                 ]},
            ]
        },
    ]

    for s_data in semestres_data:
        sem = Semestre(code=s_data["code"], nom=s_data["nom"])
        db.session.add(sem)
        db.session.flush()
        for b_data in s_data["blocs"]:
            bloc = BlocCompetence(code=b_data["code"], nom=b_data["nom"], semestre_id=sem.id)
            db.session.add(bloc)
            db.session.flush()
            for (code, nom) in b_data["competences"]:
                ac = CompetenceAC(code=code, nom=nom, niveau="non acquis", bloc_id=bloc.id)
                db.session.add(ac)

    db.session.commit()
    print("✅ Base de données initialisée avec les données BUT.")

def create_admin():
    """Crée le compte admin s'il n'existe pas."""
    if not User.query.filter_by(username=Config.ADMIN_USERNAME).first():
        admin = User(username=Config.ADMIN_USERNAME)
        admin.set_password(Config.ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()
        print("✅ Compte admin créé.")

# ============================================================
#  Routes publiques
# ============================================================

@app.route("/")
def index():
    """Page profil de l'étudiant."""
    return render_template("index.html", student=STUDENT)

@app.route("/competences")
def competences():
    """Récapitulatif de toutes les compétences."""
    semestres = Semestre.query.order_by(Semestre.code).all()
    niveaux_couleurs = {
        "non acquis":            "danger",
        "en cours d'acquisition": "warning",
        "presque acquis":         "info",
        "acquis":                 "success",
        "expert":                 "primary",
    }
    return render_template("competences.html",
                           student=STUDENT,
                           semestres=semestres,
                           niveaux_couleurs=niveaux_couleurs)

# ============================================================
#  Authentification
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("formulaire"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash("Connexion réussie !", "success")
            return redirect(url_for("formulaire"))
        flash("Identifiants incorrects.", "danger")
    return render_template("login.html", student=STUDENT)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Déconnexion réussie.", "info")
    return redirect(url_for("index"))

# ============================================================
#  Espace protégé — Formulaire de compétences
# ============================================================

@app.route("/formulaire", methods=["GET", "POST"])
@login_required
def formulaire():
    semestres = Semestre.query.order_by(Semestre.code).all()

    if request.method == "POST":
        competence_id = request.form.get("competence_id")
        niveau        = request.form.get("niveau")

        # Validation
        if not competence_id or not niveau:
            flash("Merci de sélectionner une compétence et un niveau.", "warning")
            return redirect(url_for("formulaire"))

        if niveau not in NIVEAUX:
            flash("Niveau invalide.", "danger")
            return redirect(url_for("formulaire"))

        # Mise à jour (requête paramétrée via ORM → pas d'injection SQL possible)
        ac = CompetenceAC.query.get(int(competence_id))
        if not ac:
            flash("Compétence introuvable.", "danger")
            return redirect(url_for("formulaire"))

        ac.niveau = niveau
        db.session.commit()
        flash(f"✅ Compétence « {ac.nom} » mise à jour : {niveau}", "success")
        return redirect(url_for("formulaire"))

    return render_template("formulaire.html",
                           student=STUDENT,
                           semestres=semestres,
                           niveaux=NIVEAUX)

@app.route("/supprimer/<int:competence_id>", methods=["POST"])
@login_required
def supprimer_competence(competence_id):
    """Remet une compétence à 'non acquis'."""
    ac = CompetenceAC.query.get_or_404(competence_id)
    ac.niveau = "non acquis"
    db.session.commit()
    flash(f"Compétence « {ac.nom} » remise à zéro.", "info")
    return redirect(url_for("competences"))

# ============================================================
#  Point d'entrée
# ============================================================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_database()
        create_admin()
    app.run(debug=True, host="0.0.0.0", port=5000)
