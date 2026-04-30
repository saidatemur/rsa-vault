# -*- coding: utf-8 -*-
"""
RSA Vault - Çekirdek Yönetici Modülü
Tüm kriptografik işlemler, kimlik doğrulama ve kasa yönetimi bu modülde.
"""

import os
import json
import base64
import secrets
import string

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class RSAVaultManager:
    """
    RSA tabanlı şifre kasası.

    Attributes:
        vault_dir : Veri ve anahtar dosyalarının saklandığı dizin.
        is_authenticated : Oturum durumu.
        public_key / private_key : Yüklü RSA anahtar çifti.
    """

    KEY_SIZE = 4096
    PBKDF2_ITERATIONS = 390_000  # OWASP 2023 tavsiyesi

    def __init__(self, vault_dir: str = None):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.vault_dir = vault_dir or os.path.join(base, "data")
        self.keys_dir = os.path.join(os.path.dirname(self.vault_dir), "keys")

        os.makedirs(self.vault_dir, exist_ok=True)
        os.makedirs(self.keys_dir, exist_ok=True)

        self._db_path = os.path.join(self.vault_dir, "vault.json")
        self._cfg_path = os.path.join(self.vault_dir, "config.json")

        self.private_key = None
        self.public_key = None
        self.is_authenticated = False

        self._vault = self._load_json(self._db_path)
        self._config = self._load_json(self._cfg_path)

    # ------------------------------------------------------------------ #
    #  Yardımcı                                                            #
    # ------------------------------------------------------------------ #

    def _load_json(self, path: str) -> dict:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_json(self, path: str, data: dict) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _hash_password(self, password: str, salt: bytes = None):
        """PBKDF2-HMAC-SHA256 ile şifre hash'i üretir. Salt döner."""
        if salt is None:
            salt = secrets.token_bytes(32)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=self.PBKDF2_ITERATIONS,
        )
        key = kdf.derive(password.encode("utf-8"))
        return base64.b64encode(key).decode(), base64.b64encode(salt).decode()

    # ------------------------------------------------------------------ #
    #  Kimlik Doğrulama                                                    #
    # ------------------------------------------------------------------ #

    def set_master_password(self, password: str) -> str:
        """İlk kullanımda master şifre oluşturur."""
        hashed, salt = self._hash_password(password)
        self._config["master_hash"] = hashed
        self._config["master_salt"] = salt
        self._save_json(self._cfg_path, self._config)
        return "✅ Master şifre oluşturuldu."

    def login(self, password: str) -> str:
        if "master_hash" not in self._config:
            msg = self.set_master_password(password)
            self.is_authenticated = True
            return f"{msg}\n🔓 İlk giriş başarılı!"
        salt = base64.b64decode(self._config["master_salt"])
        hashed, _ = self._hash_password(password, salt)
        if hashed == self._config["master_hash"]:
            self.is_authenticated = True
            return "🔓 Giriş başarılı!"
        return "❌ Hata: Yanlış master şifre!"

    def logout(self) -> str:
        self._save_json(self._db_path, self._vault)
        self._save_json(self._cfg_path, self._config)
        self.private_key = None
        self.public_key = None
        self.is_authenticated = False
        return "🔒 Oturum güvenli şekilde kapatıldı."

    def _require_auth(self) -> bool:
        return self.is_authenticated

    # ------------------------------------------------------------------ #
    #  Anahtar Yönetimi                                                    #
    # ------------------------------------------------------------------ #

    def generate_keys(self, key_password: str = None) -> str:
        if not self._require_auth():
            return "🔒 Önce giriş yapmalısınız!"
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=self.KEY_SIZE,
        )
        self.public_key = self.private_key.public_key()
        self._save_keys(key_password)
        return f"✨ {self.KEY_SIZE}-bit RSA anahtar çifti oluşturuldu ve kaydedildi."

    def _save_keys(self, key_password: str = None) -> None:
        enc = (
            serialization.BestAvailableEncryption(key_password.encode())
            if key_password
            else serialization.NoEncryption()
        )
        priv_path = os.path.join(self.keys_dir, "private_key.pem")
        pub_path = os.path.join(self.keys_dir, "public_key.pem")

        with open(priv_path, "wb") as f:
            f.write(
                self.private_key.private_bytes(
                    serialization.Encoding.PEM,
                    serialization.PrivateFormat.PKCS8,
                    enc,
                )
            )
        with open(pub_path, "wb") as f:
            f.write(
                self.public_key.public_bytes(
                    serialization.Encoding.PEM,
                    serialization.PublicFormat.SubjectPublicKeyInfo,
                )
            )

    def load_keys(self, key_password: str = None) -> str:
        if not self._require_auth():
            return "🔒 Önce giriş yapmalısınız!"
        priv_path = os.path.join(self.keys_dir, "private_key.pem")
        pub_path = os.path.join(self.keys_dir, "public_key.pem")
        if not os.path.exists(priv_path):
            return "❌ Anahtar dosyası bulunamadı. Önce anahtar üretin."
        try:
            with open(priv_path, "rb") as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=key_password.encode() if key_password else None,
                )
            with open(pub_path, "rb") as f:
                self.public_key = serialization.load_pem_public_key(f.read())
            return "🔐 Anahtarlar yüklendi, kasa açıldı."
        except Exception as e:
            return f"❌ Anahtar yükleme hatası: {e}"

    def keys_exist(self) -> bool:
        return os.path.exists(os.path.join(self.keys_dir, "private_key.pem"))

    # ------------------------------------------------------------------ #
    #  Şifre İşlemleri                                                     #
    # ------------------------------------------------------------------ #

    def _oaep_padding(self):
        return padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        )

    def add_password(self, label: str, password_text: str) -> str:
        if not self._require_auth():
            return "🔒 Giriş yapmalısınız!"
        if not self.public_key:
            return "❌ Önce anahtar üretin veya yükleyin."
        if not label.strip():
            return "❌ Hesap adı boş olamaz."
        encrypted = self.public_key.encrypt(
            password_text.encode("utf-8"),
            self._oaep_padding(),
        )
        self._vault[label] = base64.b64encode(encrypted).decode()
        self._save_json(self._db_path, self._vault)
        return f"✅ '{label}' kasaya eklendi."

    def get_password(self, label: str) -> str:
        if not self._require_auth():
            return "🔒 Giriş yapmalısınız!"
        if not self.private_key:
            return "❌ Özel anahtar yüklü değil."
        if label not in self._vault:
            return "❌ Kayıt bulunamadı."
        try:
            encrypted_data = base64.b64decode(self._vault[label])
            decrypted = self.private_key.decrypt(encrypted_data, self._oaep_padding())
            return decrypted.decode("utf-8")
        except Exception:
            return "❌ Deşifre hatası. Doğru anahtar yüklü mü?"

    def delete_password(self, label: str) -> str:
        if not self._require_auth():
            return "🔒 Giriş yapmalısınız!"
        if label in self._vault:
            del self._vault[label]
            self._save_json(self._db_path, self._vault)
            return f"🗑️ '{label}' silindi."
        return "❌ Kayıt bulunamadı."

    def list_labels(self) -> list:
        return list(self._vault.keys())

    # ------------------------------------------------------------------ #
    #  Şifre Üretici                                                       #
    # ------------------------------------------------------------------ #

    def generate_strong_password(self, length: int = 20) -> str:
        """Kriptografik olarak güçlü rastgele şifre üretir."""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
        # En az 1 büyük, 1 küçük, 1 rakam, 1 özel karakter garantisi
        while True:
            pwd = "".join(secrets.choice(alphabet) for _ in range(length))
            if (
                any(c.isupper() for c in pwd)
                and any(c.islower() for c in pwd)
                and any(c.isdigit() for c in pwd)
                and any(c in "!@#$%^&*()-_=+" for c in pwd)
            ):
                return pwd
