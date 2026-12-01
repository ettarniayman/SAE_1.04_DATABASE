# ============================================================
#  config.py  —  Fichier de configuration du portfolio
#  Modifie uniquement ce fichier pour personnaliser le site
# ============================================================

# --- Infos étudiant ---
STUDENT = {
    "nom":        "Ettar",
    "prenom":     "Ton Prénom",
    "email":      "ton.email@etudiant.fr",
    "promotion":  "BUT Informatique 2024-2025",
    "photo":      "images/photo.jpg",   # chemin relatif dans assets/
    "description": "Étudiant en BUT Informatique, passionné par le développement web et les nouvelles technologies.",
    "github":     "https://github.com/tonpseudo",
    "linkedin":   "https://linkedin.com/in/tonpseudo",
}

# --- Configuration Flask ---
class Config:
    SECRET_KEY = "change_moi_en_prod_svp_123"
    # URI de connexion PostgreSQL (utilisée par SQLAlchemy)
    # Format : postgresql://user:password@host:port/dbname
    SQLALCHEMY_DATABASE_URI = "postgresql://portfolio_user:portfolio_pass@db:5432/portfolio_db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Compte admin pour l'espace protégé
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"   # sera hashé au démarrage
