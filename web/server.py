# -*- coding: utf-8 -*-
"""
RSA Vault — Flask Web Sunucusu
Aynı ağdaki tüm cihazlardan (telefon, tablet, PC) erişilebilir.
"""

import os
import sys
import secrets

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, session, send_from_directory
from core.manager import RSAVaultManager

app = Flask(__name__, static_folder="static")
app.secret_key = secrets.token_hex(32)  # Her başlatmada yeni session key

# Tek bir manager instance — sunucu yaşadığı sürece bellekte
manager = RSAVaultManager()


# ------------------------------------------------------------------ #
#  Yardımcı                                                            #
# ------------------------------------------------------------------ #

def ok(data: dict = None, **kwargs):
    payload = {"ok": True}
    if data:
        payload.update(data)
    payload.update(kwargs)
    return jsonify(payload)


def err(msg: str, status: int = 400):
    return jsonify({"ok": False, "error": msg}), status


def require_auth(fn):
    """Decorator: oturum yoksa 401 döner."""
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("authenticated") or not manager.is_authenticated:
            return err("Oturum açık değil.", 401)
        return fn(*args, **kwargs)
    return wrapper


# ------------------------------------------------------------------ #
#  Statik Dosya (tek sayfa uygulama)                                   #
# ------------------------------------------------------------------ #

@app.route("/")
def index():
    return send_from_directory("static", "index.html")


# ------------------------------------------------------------------ #
#  Auth Endpointleri                                                   #
# ------------------------------------------------------------------ #

@app.route("/api/status")
def status():
    return ok(
        authenticated=session.get("authenticated", False),
        keys_loaded=bool(manager.public_key),
        keys_exist=manager.keys_exist(),
        vault_count=len(manager.list_labels()) if manager.is_authenticated else 0,
    )


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    password = data.get("password", "")
    if not password:
        return err("Şifre boş olamaz.")
    result = manager.login(password)
    if manager.is_authenticated:
        session["authenticated"] = True
        session.permanent = False
        return ok(message=result)
    return err(result, 401)


@app.route("/api/logout", methods=["POST"])
@require_auth
def logout():
    msg = manager.logout()
    session.clear()
    return ok(message=msg)


# ------------------------------------------------------------------ #
#  Anahtar Endpointleri                                                #
# ------------------------------------------------------------------ #

@app.route("/api/keys/generate", methods=["POST"])
@require_auth
def generate_keys():
    data = request.get_json(silent=True) or {}
    key_password = data.get("key_password") or None
    result = manager.generate_keys(key_password)
    return ok(message=result)


@app.route("/api/keys/load", methods=["POST"])
@require_auth
def load_keys():
    data = request.get_json(silent=True) or {}
    key_password = data.get("key_password") or None
    result = manager.load_keys(key_password)
    success = "❌" not in result
    if success:
        return ok(message=result)
    return err(result)


# ------------------------------------------------------------------ #
#  Kasa Endpointleri                                                   #
# ------------------------------------------------------------------ #

@app.route("/api/vault", methods=["GET"])
@require_auth
def list_vault():
    return ok(labels=manager.list_labels())


@app.route("/api/vault", methods=["POST"])
@require_auth
def add_password():
    data = request.get_json(silent=True) or {}
    label = data.get("label", "").strip()
    password = data.get("password", "")
    if not label:
        return err("Hesap adı boş olamaz.")
    if not password:
        return err("Şifre boş olamaz.")
    result = manager.add_password(label, password)
    if "✅" in result:
        return ok(message=result)
    return err(result)


@app.route("/api/vault/<label>", methods=["GET"])
@require_auth
def get_password(label):
    result = manager.get_password(label)
    if "❌" in result:
        return err(result)
    return ok(password=result)


@app.route("/api/vault/<label>", methods=["DELETE"])
@require_auth
def delete_password(label):
    result = manager.delete_password(label)
    if "❌" in result:
        return err(result)
    return ok(message=result)


# ------------------------------------------------------------------ #
#  Yardımcı Endpointler                                                #
# ------------------------------------------------------------------ #

@app.route("/api/generate-password")
@require_auth
def generate_password():
    length = request.args.get("length", 20, type=int)
    length = max(12, min(length, 64))
    return ok(password=manager.generate_strong_password(length))


# ------------------------------------------------------------------ #
#  Başlatma                                                            #
# ------------------------------------------------------------------ #

if __name__ == "__main__":
    import socket
    hostname = socket.gethostname()
    try:
        local_ip = socket.gethostbyname(hostname)
    except Exception:
        local_ip = "127.0.0.1"

    print("\n" + "=" * 50)
    print("  🔐  RSA Vault Web Sunucusu başlatılıyor...")
    print("=" * 50)
    print(f"  Bilgisayar  : http://localhost:5000")
    print(f"  Telefon/LAN : http://{local_ip}:5000")
    print("  Durdurmak için: Ctrl+C")
    print("=" * 50 + "\n")

    app.run(host="0.0.0.0", port=5000, debug=False)
