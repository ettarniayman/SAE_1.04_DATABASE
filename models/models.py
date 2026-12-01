# ============================================================
#  models/models.py  —  Modèles SQLAlchemy
# ============================================================

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# -------------------------------------------------------------------
# Niveaux d'acquisition possibles
# -------------------------------------------------------------------
NIVEAUX = [
    "non acquis",
    "en cours d'acquisition",
    "presque acquis",
    "acquis",
    "expert",
]

# -------------------------------------------------------------------
# Modèle Semestre
# -------------------------------------------------------------------
class Semestre(db.Model):
    __tablename__ = "semestre"

    id   = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20),  nullable=False, unique=True)   # ex: "S1"
    nom  = db.Column(db.String(100), nullable=False)                 # ex: "Semestre 1"

    # Relation : un semestre → plusieurs blocs
    blocs = db.relationship("BlocCompetence", backref="semestre", lazy=True, cascade="all, delete")

    def __repr__(self):
        return f"<Semestre {self.code}>"

# -------------------------------------------------------------------
# Modèle Bloc de compétences
# -------------------------------------------------------------------
class BlocCompetence(db.Model):
    __tablename__ = "bloc_competence"

    id          = db.Column(db.Integer, primary_key=True)
    code        = db.Column(db.String(20),  nullable=False)   # ex: "B1"
    nom         = db.Column(db.String(200), nullable=False)   # ex: "Réaliser un développement"
    semestre_id = db.Column(db.Integer, db.ForeignKey("semestre.id"), nullable=False)

    # Relation : un bloc → plusieurs compétences
    competences = db.relationship("CompetenceAC", backref="bloc", lazy=True, cascade="all, delete")

    def __repr__(self):
        return f"<Bloc {self.code} - {self.nom}>"

# -------------------------------------------------------------------
# Modèle Compétence (Apprentissage Critique)
# -------------------------------------------------------------------
class CompetenceAC(db.Model):
    __tablename__ = "competence_ac"

    id        = db.Column(db.Integer, primary_key=True)
    code      = db.Column(db.String(20),  nullable=False)    # ex: "AC1.1"
    nom       = db.Column(db.String(300), nullable=False)    # intitulé de la compétence
    niveau    = db.Column(db.String(50),  nullable=False, default="non acquis")
    bloc_id   = db.Column(db.Integer, db.ForeignKey("bloc_competence.id"), nullable=False)

    def __repr__(self):
        return f"<CompetenceAC {self.code} - {self.niveau}>"

# -------------------------------------------------------------------
# Modèle User (pour l'authentification Flask-Login)
# -------------------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = "user"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"
