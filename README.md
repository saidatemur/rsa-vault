# 🔐 RSA Vault — Şifre Kasası

RSA-4096 + PBKDF2 ile güvence altına alınmış yerel şifre yöneticisi.

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

```bash
# Masaüstü arayüzü (Tkinter)
python main.py

# Web arayüzü — telefon + PC erişimi (aynı Wi-Fi ağında)
python main.py --web

# Komut satırı arayüzü
python main.py --cli
```

### Web Arayüzü (Telefon Erişimi)

`python main.py --web` komutunu çalıştırdığınızda terminal şunu gösterir:

```
Bilgisayar  : http://localhost:5000
Telefon/LAN : http://192.168.1.xx:5000
```

Telefonunuzdan tarayıcıyı açıp `http://192.168.1.xx:5000` adresine gidin.
Telefon ve bilgisayarın **aynı Wi-Fi ağında** olması yeterli, kurulum gerekmez.

## Proje Yapısı

```
rsa_vault/
├── main.py              ← Başlangıç noktası
├── requirements.txt
├── core/
│   └── manager.py       ← Tüm kriptografik mantık
├── gui/
│   ├── desktop_app.py   ← Tkinter masaüstü arayüzü
│   └── cli.py           ← Komut satırı arayüzü
├── web/
│   ├── server.py        ← Flask API sunucusu
│   └── static/
│       └── index.html   ← Mobil uyumlu web arayüzü
├── data/                ← vault.json, config.json (otomatik oluşur)
└── keys/                ← private_key.pem, public_key.pem (otomatik oluşur)
```

## Güvenlik

| Özellik | Detay |
|---|---|
| RSA Anahtar Boyutu | 4096-bit |
| Şifreleme Dolgusu | OAEP + SHA-256 |
| Master Şifre Hash | PBKDF2-HMAC-SHA256, 390.000 iterasyon |
| Anahtar Dosya Şifreleme | AES (BestAvailableEncryption) |

> ⚠️ `keys/private_key.pem` dosyasını güvenli bir yerde yedekleyin.
> Özel anahtar olmadan kasadaki şifreler **kurtarılamaz**.
