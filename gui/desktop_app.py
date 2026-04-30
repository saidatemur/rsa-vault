# -*- coding: utf-8 -*-
"""
RSA Vault - Masaüstü Arayüzü (Tkinter)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from core.manager import RSAVaultManager


class RSAVaultApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🔐 RSA Vault v3.0")
        self.geometry("520x640")
        self.resizable(False, False)
        self.configure(bg="#1e1e2e")

        self.manager = RSAVaultManager()

        self.withdraw()  # Giriş tamamlanana kadar gizle
        self._show_login()

    # ------------------------------------------------------------------ #
    #  Giriş Ekranı                                                        #
    # ------------------------------------------------------------------ #

    def _show_login(self):
        pwd = simpledialog.askstring(
            "RSA Vault — Giriş",
            "Master şifrenizi girin:\n(İlk kullanımda yeni şifre oluşturulur)",
            show="*",
            parent=self,
        )
        if not pwd:
            self.destroy()
            return
        result = self.manager.login(pwd)
        if self.manager.is_authenticated:
            self.deiconify()
            self._build_ui()
        else:
            messagebox.showerror("Giriş Başarısız", result, parent=self)
            self.destroy()

    # ------------------------------------------------------------------ #
    #  Ana Arayüz                                                          #
    # ------------------------------------------------------------------ #

    def _build_ui(self):
        BG = "#1e1e2e"
        CARD = "#2a2a3e"
        ACCENT = "#7c6af7"
        FG = "#cdd6f4"
        MUTED = "#6c7086"

        # Başlık
        tk.Label(
            self,
            text="🔐  RSA VAULT",
            font=("Segoe UI", 16, "bold"),
            bg=BG,
            fg=ACCENT,
        ).pack(pady=(16, 4))

        self._status_var = tk.StringVar(value="⏳ Anahtar bekleniyor...")
        tk.Label(self, textvariable=self._status_var, font=("Segoe UI", 9),
                 bg=BG, fg=MUTED).pack()

        # --- Anahtar Yönetimi ---
        kf = self._card(self, "Anahtar Yönetimi")
        self._btn(kf, "Yeni 4096-bit Anahtar Üret", self._gen_keys, "#313244")
        self._btn(kf, "Anahtarları Dosyadan Yükle", self._load_keys, "#313244")

        # --- Şifre Ekleme ---
        af = self._card(self, "Şifre Kaydet")

        tk.Label(af, text="Hesap Adı", font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(anchor="w")
        self._ent_label = ttk.Entry(af, font=("Segoe UI", 10))
        self._ent_label.pack(fill="x", pady=(2, 6))

        tk.Label(af, text="Şifre", font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(anchor="w")
        pw_row = tk.Frame(af, bg=CARD)
        pw_row.pack(fill="x")
        self._ent_pass = ttk.Entry(pw_row, font=("Segoe UI", 10), show="•")
        self._ent_pass.pack(side="left", fill="x", expand=True)

        self._show_pw = tk.BooleanVar()
        ttk.Checkbutton(
            pw_row, text="Göster", variable=self._show_pw,
            command=self._toggle_pw
        ).pack(side="left", padx=4)

        btn_row = tk.Frame(af, bg=CARD)
        btn_row.pack(fill="x", pady=(8, 0))
        self._btn(btn_row, "🎲 Şifre Öner", self._suggest_pw, ACCENT, side="left")
        self._btn(btn_row, "💾 Kasaya Kaydet", self._save_pw, "#40b080", side="left")

        # --- Kayıtlı Şifreler ---
        lf = self._card(self, "Kasadaki Şifreler")
        list_frame = tk.Frame(lf, bg=CARD)
        list_frame.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self._listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Segoe UI", 10),
            bg="#313244",
            fg=FG,
            selectbackground=ACCENT,
            relief="flat",
            height=8,
        )
        self._listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self._listbox.yview)

        btn_row2 = tk.Frame(lf, bg=CARD)
        btn_row2.pack(fill="x", pady=(6, 0))
        self._btn(btn_row2, "🔓 Şifreyi Göster", self._view_pw, "#40b080", side="left")
        self._btn(btn_row2, "🗑️ Sil", self._del_pw, "#e06c75", side="left")

        self._refresh_list()

    # ------------------------------------------------------------------ #
    #  Yardımcı Widget Oluşturucular                                        #
    # ------------------------------------------------------------------ #

    def _card(self, parent, title):
        CARD = "#2a2a3e"
        frame = tk.LabelFrame(
            parent,
            text=f"  {title}  ",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg="#a6adc8",
            bd=0,
            padx=10,
            pady=8,
        )
        frame.pack(fill="x", padx=14, pady=6)
        return frame

    def _btn(self, parent, text, cmd, bg="#40b080", side="top"):
        b = tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=5,
            cursor="hand2",
        )
        if side == "left":
            b.pack(side="left", expand=True, fill="x", padx=2, pady=2)
        else:
            b.pack(fill="x", pady=2)
        return b

    # ------------------------------------------------------------------ #
    #  İşlemler                                                            #
    # ------------------------------------------------------------------ #

    def _toggle_pw(self):
        self._ent_pass.config(show="" if self._show_pw.get() else "•")

    def _refresh_list(self):
        self._listbox.delete(0, tk.END)
        for label in self.manager.list_labels():
            self._listbox.insert(tk.END, f"  {label}")
        count = len(self.manager.list_labels())
        key_ok = bool(self.manager.public_key)
        self._status_var.set(
            f"{'✅ Anahtar yüklü' if key_ok else '❌ Anahtar yok'}  •  {count} kayıt"
        )

    def _gen_keys(self):
        kp = simpledialog.askstring(
            "Anahtar Şifresi",
            "Özel anahtar dosyasını koruyacak şifre\n(Boş bırakırsanız şifresiz kaydedilir):",
            show="*",
            parent=self,
        )
        result = self.manager.generate_keys(kp if kp else None)
        messagebox.showinfo("Anahtar Üretimi", result, parent=self)
        self._refresh_list()

    def _load_keys(self):
        kp = simpledialog.askstring(
            "Anahtar Yükle",
            "Anahtar dosyasının şifresini girin:",
            show="*",
            parent=self,
        )
        result = self.manager.load_keys(kp if kp else None)
        if "❌" in result:
            messagebox.showerror("Hata", result, parent=self)
        else:
            messagebox.showinfo("Başarılı", result, parent=self)
        self._refresh_list()

    def _suggest_pw(self):
        pw = self.manager.generate_strong_password()
        self._ent_pass.delete(0, tk.END)
        self._ent_pass.insert(0, pw)
        self._show_pw.set(True)
        self._ent_pass.config(show="")

    def _save_pw(self):
        label = self._ent_label.get().strip()
        pw = self._ent_pass.get()
        if not label or not pw:
            messagebox.showwarning("Eksik Bilgi", "Hesap adı ve şifre boş olamaz.", parent=self)
            return
        result = self.manager.add_password(label, pw)
        if "✅" in result:
            self._ent_label.delete(0, tk.END)
            self._ent_pass.delete(0, tk.END)
            self._refresh_list()
            messagebox.showinfo("Kaydedildi", result, parent=self)
        else:
            messagebox.showerror("Hata", result, parent=self)

    def _view_pw(self):
        sel = self._listbox.curselection()
        if not sel:
            messagebox.showinfo("Bilgi", "Lütfen bir kayıt seçin.", parent=self)
            return
        label = self._listbox.get(sel[0]).strip()
        result = self.manager.get_password(label)
        if "❌" in result:
            messagebox.showerror("Hata", result, parent=self)
        else:
            # Şifreyi güvenli küçük pencerede göster
            win = tk.Toplevel(self)
            win.title(label)
            win.geometry("340x120")
            win.configure(bg="#1e1e2e")
            win.resizable(False, False)
            tk.Label(win, text=f"🔑  {label}", font=("Segoe UI", 11, "bold"),
                     bg="#1e1e2e", fg="#cdd6f4").pack(pady=(14, 4))
            ent = ttk.Entry(win, font=("Segoe UI", 12), justify="center")
            ent.insert(0, result)
            ent.config(state="readonly")
            ent.pack(fill="x", padx=20)
            tk.Button(win, text="Kapat", command=win.destroy,
                      bg="#313244", fg="white", relief="flat",
                      font=("Segoe UI", 9), padx=10, pady=4).pack(pady=10)

    def _del_pw(self):
        sel = self._listbox.curselection()
        if not sel:
            return
        label = self._listbox.get(sel[0]).strip()
        if messagebox.askyesno("Silme Onayı", f"'{label}' kalıcı olarak silinecek.\nEmin misiniz?", parent=self):
            result = self.manager.delete_password(label)
            self._refresh_list()
            messagebox.showinfo("Silindi", result, parent=self)

    def destroy(self):
        if self.manager.is_authenticated:
            self.manager.logout()
        super().destroy()


if __name__ == "__main__":
    app = RSAVaultApp()
    app.mainloop()
