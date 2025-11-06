import tkinter as tk
from tkinter import ttk, messagebox
from models import login_user

class LoginWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.title("Login - PDV")
        self.resizable(False, False)
        self.grab_set()  # modal

        self.on_success = on_success

        frm = ttk.Frame(self, padding=16)
        frm.grid(column=0, row=0, sticky="nsew")

        ttk.Label(frm, text="Usuário").grid(row=0, column=0, sticky="w")
        self.ent_user = ttk.Entry(frm, width=28)
        self.ent_user.grid(row=0, column=1, pady=4)

        ttk.Label(frm, text="Senha").grid(row=1, column=0, sticky="w")
        self.ent_pass = ttk.Entry(frm, width=28, show="*")
        self.ent_pass.grid(row=1, column=1, pady=4)

        self.btn = ttk.Button(frm, text="Entrar", command=self.do_login)
        self.btn.grid(row=2, column=0, columnspan=2, pady=8, sticky="ew")

        self.ent_user.insert(0, "admin")
        self.ent_pass.insert(0, "1234")
        self.ent_pass.bind("<Return>", lambda e: self.do_login())

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def do_login(self):
        u = self.ent_user.get().strip()
        p = self.ent_pass.get().strip()
        user = login_user(u, p)
        if user:
            self.on_success(user)
            self.destroy()
        else:
            messagebox.showerror("Erro", "Usuário ou senha inválidos.")

    def on_close(self):
        # encerra app se fechar login
        self.master.destroy()
