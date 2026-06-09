from cryptography.fernet import Fernet
import os

def get_cipher():
    key = os.getenv("FERNET_KEY")
    return Fernet(key.encode())

def chiffrer_vote(candidat_id):
    cipher = get_cipher()
    message = f"vote:{candidat_id}".encode()
    return cipher.encrypt(message).decode()

def dechiffrer_vote(vote_chiffre):
    cipher = get_cipher()
    return cipher.decrypt(vote_chiffre.encode()).decode()