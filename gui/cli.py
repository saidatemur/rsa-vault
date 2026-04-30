# -*- coding: utf-8 -*-
"""
RSA Vault - Komut Satırı Arayüzü
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.manager import RSAVaultManager


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def header():
    print("=" * 45)
    print("       🔐  RSA VAULT  —  Şifre Kasası")
    print("=" * 45)


def main():
    manager = RSAVaultManager()

    # --- Giriş ---
    print()
    header()
    print("\n🔑 Master şifrenizi girin (ilk kullanımda yeni şifre oluşturulur):")
    import getpass
    pwd = getpass.getpass("  Master şifre: ")
    print(manager.login(pwd))
    if not manager.is_authenticated:
        sys.exit(1)

    while True:
        print()
        header()
        keys_status = "✅ Yüklü" if manager.public_key else "❌ Yüklü Değil"
        print(f"  Anahtar Durumu : {keys_status}")
        print(f"  Kasadaki Kayıt : {len(manager.list_labels())}")
        print()
        print("  1. Yeni 4096-bit Anahtar Üret")
        print("  2. Anahtarları Dosyadan Yükle")
        print("  3. Yeni Şifre Ekle")
        print("  4. Şifre Görüntüle")
        print("  5. Şifre Sil")
        print("  6. Tüm Kayıtları Listele")
        print("  7. Güçlü Şifre Üret")
        print("  8. Güvenli Çıkış")
        print()

        choice = input("  Seçiminiz: ").strip()

        if choice == "1":
            kp = getpass.getpass("  Anahtar dosyası şifresi (boş = şifresiz): ")
            print(" ", manager.generate_keys(kp if kp else None))

        elif choice == "2":
            kp = getpass.getpass("  Anahtar dosyası şifresi: ")
            print(" ", manager.load_keys(kp if kp else None))

        elif choice == "3":
            if not manager.public_key:
                print("  ❌ Önce anahtar üretin veya yükleyin.")
                continue
            label = input("  Hesap adı: ").strip()
            pw = getpass.getpass("  Şifre (boş bırakırsanız otomatik üretilir): ")
            if not pw:
                pw = manager.generate_strong_password()
                print(f"  ✨ Üretilen şifre: {pw}  ← Kopyalayın, tekrar gösterilmez!")
            print(" ", manager.add_password(label, pw))

        elif choice == "4":
            label = input("  Hesap adı: ").strip()
            result = manager.get_password(label)
            print(f"  🔓 {label}: {result}")

        elif choice == "5":
            label = input("  Silmek istediğiniz hesap adı: ").strip()
            confirm = input(f"  '{label}' silinecek. Emin misiniz? (e/h): ").strip().lower()
            if confirm == "e":
                print(" ", manager.delete_password(label))

        elif choice == "6":
            labels = manager.list_labels()
            if labels:
                print(f"\n  📋 Kasadaki {len(labels)} kayıt:")
                for i, lbl in enumerate(labels, 1):
                    print(f"    {i:2}. {lbl}")
            else:
                print("  ℹ️  Kasa boş.")

        elif choice == "7":
            length = input("  Şifre uzunluğu (varsayılan 20): ").strip()
            length = int(length) if length.isdigit() else 20
            print(f"  🎲 Üretilen şifre: {manager.generate_strong_password(length)}")

        elif choice == "8":
            print(" ", manager.logout())
            break

        else:
            print("  ⚠️  Geçersiz seçim.")

        input("\n  [Enter ile devam]")


if __name__ == "__main__":
    main()
