import jwt
import os
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, redirect, url_for
from extensions import db

def generate_token(user_id, role):
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=2)
    }
    return jwt.encode(payload, os.getenv("JWT_SECRET"), algorithm="HS256")

def decode_token(token):
    return jwt.decode(token, os.getenv("JWT_SECRET"), algorithms=["HS256"])

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('token')
        if not token:
            return redirect(url_for('main.login'))
        try:
            data = decode_token(token)
            request.user = data
        except:
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('token')
        if not token:
            return redirect(url_for('main.login'))
        try:
            data = decode_token(token)
            if data['role'] != 'admin':
                return jsonify({"erreur": "Accès refusé"}), 403
            request.user = data
        except:
            return redirect(url_for('main.login'))
        return f(*args, **kwargs)
    return decorated