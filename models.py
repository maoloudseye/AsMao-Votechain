from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Election(db.Model):
    __tablename__ = 'election'
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    ouverte = db.Column(db.Boolean, default=False)
    date_debut = db.Column(db.DateTime, default=datetime.utcnow)
    candidats = db.relationship('Candidat', backref='election', lazy=True, cascade='all, delete-orphan')
    votes = db.relationship('Vote', backref='election', lazy=True, cascade='all, delete-orphan')

class Electeur(db.Model):
    __tablename__ = 'electeur'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mot_de_passe = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='electeur')
    login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    votes = db.relationship('Vote', backref='electeur', lazy=True)

    def set_password(self, p):
        self.mot_de_passe = generate_password_hash(p)

    def check_password(self, p):
        return check_password_hash(self.mot_de_passe, p)

    def a_deja_vote(self, election_id):
        return Vote.query.filter_by(
            electeur_id=self.id,
            election_id=election_id
        ).first() is not None

class Candidat(db.Model):
    __tablename__ = 'candidat'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    election_id = db.Column(db.Integer, db.ForeignKey('election.id'), nullable=False)
    votes = db.relationship('Vote', backref='candidat', lazy=True)

    def nb_votes(self):
        return Vote.query.filter_by(candidat_id=self.id).count()

class Vote(db.Model):
    __tablename__ = 'vote'
    __table_args__ = (
        db.UniqueConstraint('electeur_id', 'election_id', name='unique_vote_par_election'),
    )
    id = db.Column(db.Integer, primary_key=True)
    electeur_id = db.Column(db.Integer, db.ForeignKey('electeur.id'), nullable=False)
    candidat_id = db.Column(db.Integer, db.ForeignKey('candidat.id'), nullable=False)
    election_id = db.Column(db.Integer, db.ForeignKey('election.id'), nullable=False)
    vote_chiffre = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Bloc(db.Model):
    __tablename__ = 'bloc'
    id = db.Column(db.Integer, primary_key=True)
    index = db.Column(db.Integer, nullable=False)
    vote_chiffre = db.Column(db.Text, nullable=False)
    block_hash = db.Column(db.String(64), nullable=False)
    previous_hash = db.Column(db.String(64), nullable=False)
    electeur_id = db.Column(db.Integer, db.ForeignKey('electeur.id'), nullable=False)
    election_id = db.Column(db.Integer, db.ForeignKey('election.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)