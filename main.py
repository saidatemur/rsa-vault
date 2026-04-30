#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RSA Vault — Başlangıç Noktası

Kullanım:
    python main.py          → Masaüstü GUI (Tkinter)
    python main.py --web    → Web sunucusu (telefon + PC erişimi)
    python main.py --cli    → Komut satırı arayüzü
"""

import sys


def main():
    args = sys.argv[1:]

    if "--web" in args:
        from web.server import app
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

    elif "--cli" in args:
        from gui.cli import main as cli_main
        cli_main()

    else:
        try:
            import tkinter  # noqa
            from gui.desktop_app import RSAVaultApp
            app = RSAVaultApp()
            app.mainloop()
        except ImportError:
            print("⚠️  Tkinter bulunamadı. CLI moduna geçiliyor...\n")
            from gui.cli import main as cli_main
            cli_main()


if __name__ == "__main__":
    main()
