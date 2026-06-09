from flask import Blueprint, render_template, request, redirect, url_for, make_response, jsonify
from extensions import db
from models import Electeur, Candidat, Election, Vote
from auth import generate_token, token_required
from crypto import chiffrer_vote
from blockchain import blockchain
from datetime import datetime

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return redirect(url_for('main.login'))

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        electeur = Electeur.query.filter_by(email=email).first()

        if not electeur:
            return render_template('login.html', error="Email introuvable")

        if electeur.locked_until and datetime.utcnow() < electeur.locked_until:
            return render_template('login.html', error="Compte bloqué temporairement")

        if not electeur.check_password(password):
            electeur.login_attempts += 1
            if electeur.login_attempts >= 5:
                from datetime import timedelta
                electeur.locked_until = datetime.utcnow() + timedelta(minutes=15)
                electeur.login_attempts = 0
            db.session.commit()
            return render_template('login.html', error="Mot de passe incorrect")

        electeur.login_attempts = 0
        electeur.locked_until = None
        db.session.commit()

        token = generate_token(electeur.id, electeur.role)

        # Redirection selon le rôle
        if electeur.role == 'admin':
            response = make_response(redirect(url_for('admin.dashboard')))
        else:
            response = make_response(redirect(url_for('main.vote')))

        response.set_cookie('token', token, httponly=True)
        return response

    return render_template('login.html')

@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nom = request.form.get('nom')
        email = request.form.get('email')
        password = request.form.get('password')

        if Electeur.query.filter_by(email=email).first():
            return render_template('register.html', error="Email déjà utilisé")

        electeur = Electeur(nom=nom, email=email)
        electeur.set_password(password)
        db.session.add(electeur)
        db.session.commit()
        return redirect(url_for('main.login'))

    return render_template('register.html')

@main.route('/vote', methods=['GET', 'POST'])
@token_required
def vote():
    # Bloquer l'admin
    if request.user['role'] == 'admin':
        return redirect(url_for('admin.dashboard'))

    election = Election.query.filter_by(ouverte=True).first()
    electeur_id = request.user['user_id']

    if request.method == 'POST':
        candidat_id = request.form.get('candidat_id')

        # Vérifier si déjà voté pour cette élection
        deja_vote = Vote.query.filter_by(
            electeur_id=electeur_id,
            election_id=election.id
        ).first()

        if deja_vote:
            return render_template('vote.html', election=election,
                                   error="Vous avez déjà voté pour cette élection")

        vote_chiffre = chiffrer_vote(candidat_id)
        nouveau_vote = Vote(
            electeur_id=electeur_id,
            candidat_id=candidat_id,
            election_id=election.id,
            vote_chiffre=vote_chiffre
        )
        db.session.add(nouveau_vote)
        db.session.commit()

        blockchain.add_block({
            "electeur_id": electeur_id,
            "election_id": election.id,
            "vote_chiffre": vote_chiffre
        })

        return redirect(url_for('main.confirmation'))

    # Vérifier si déjà voté pour afficher le message
    deja_vote = None
    if election:
        deja_vote = Vote.query.filter_by(
            electeur_id=electeur_id,
            election_id=election.id
        ).first()

    return render_template('vote.html', election=election, deja_vote=deja_vote)

@main.route('/confirmation')
@token_required
def confirmation():
    return render_template('confirmation.html')

@main.route('/logout')
def logout():
    response = make_response(redirect(url_for('main.login')))
    response.delete_cookie('token')
    return response