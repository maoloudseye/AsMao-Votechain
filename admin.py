from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from extensions import db
from models import Candidat, Election, Vote, Electeur
from auth import admin_required
from blockchain import blockchain
from sqlalchemy import func

admin = Blueprint('admin', __name__)

@admin.route('/')
@admin_required
def dashboard():
    elections = Election.query.all()
    total_votes = Vote.query.count()
    # Exclure les admins du comptage des électeurs inscrits
    total_electeurs = Electeur.query.filter_by(role='electeur').count()
    return render_template('admin/dashboard.html',
        elections=elections,
        total_votes=total_votes,
        total_electeurs=total_electeurs
    )

@admin.route('/candidats', methods=['GET', 'POST'])
@admin_required
def candidats():
    if request.method == 'POST':
        nom = request.form.get('nom')
        description = request.form.get('description')
        election_id = request.form.get('election_id')
        candidat = Candidat(nom=nom, description=description, election_id=election_id)
        db.session.add(candidat)
        db.session.commit()
        return redirect(url_for('admin.candidats'))

    candidats = Candidat.query.all()
    elections = Election.query.all()
    return render_template('admin/candidats.html', candidats=candidats, elections=elections)

@admin.route('/elections', methods=['POST'])
@admin_required
def create_election():
    titre = request.form.get('titre')
    description = request.form.get('description', '')
    election = Election(titre=titre, description=description)
    db.session.add(election)
    db.session.commit()
    return redirect(url_for('admin.dashboard'))

@admin.route('/elections/<int:id>/toggle')
@admin_required
def toggle_election(id):
    election = Election.query.get(id)
    election.ouverte = not election.ouverte
    db.session.commit()
    return redirect(url_for('admin.dashboard'))

@admin.route('/resultats')
@admin_required
def resultats():
    resultats = db.session.query(
        Candidat.nom,
        func.count(Vote.id).label('nb_votes')
    ).join(Vote, Vote.candidat_id == Candidat.id, isouter=True)\
     .group_by(Candidat.id).all()

    chain_valide = blockchain.is_valid()
    chain = blockchain.to_list()

    return render_template('admin/resultats.html',
        resultats=resultats,
        chain_valide=chain_valide,
        chain=chain
    )

@admin.route('/elections/<int:id>/delete')
@admin_required
def delete_election(id):
    election = Election.query.get_or_404(id)
    # Supprimer d'abord les votes liés à cette élection
    Vote.query.filter_by(election_id=id).delete()
    # Supprimer ensuite les candidats liés
    Candidat.query.filter_by(election_id=id).delete()
    db.session.flush()
    # Supprimer l'élection
    db.session.delete(election)
    db.session.commit()
    return redirect(url_for('admin.dashboard'))

@admin.route('/candidats/<int:id>/delete')
@admin_required
def delete_candidat(id):
    candidat = Candidat.query.get(id)
    db.session.delete(candidat)
    db.session.commit()
    return redirect(url_for('admin.candidats'))

@admin.route('/electeurs')
@admin_required
def electeurs():
    from models import Electeur
    electeurs = Electeur.query.filter_by(role='electeur').all()
    return render_template('admin/electeurs.html', electeurs=electeurs)
