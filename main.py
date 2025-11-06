import tkinter as tk
from db import init_db, seed_admin
from ui_login import LoginWindow
from ui_main import MainWindow

def main():
    # prepara banco
    init_db()
    seed_admin()

    # janela raiz "vazia" só pra hospedar o login
    root = tk.Tk()
    root.withdraw()  # esconde até logar

    def on_login_ok(user):
        root.deiconify()
        root.destroy()  # fecha raiz provisória
        app = MainWindow(user)
        app.mainloop()

    LoginWindow(root, on_success=on_login_ok)
    root.mainloop()

if __name__ == "__main__":
    main()
