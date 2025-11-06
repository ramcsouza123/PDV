import tkinter as tk
from tkinter import ttk
from ui_pdv import PDVFrame
from ui_produtos import ProdutosFrame
from ui_clientes import ClientesFrame
from ui_vendas import VendasFrame

class MainWindow(tk.Tk):
    def __init__(self, current_user: dict):
        super().__init__()
        self.current_user = current_user
        self.title("PDV • Estoque • Clientes")
        self.geometry("1200x700")

        # tenta abrir maximizado (Windows geralmente aceita "zoomed")
        try:
            self.state("zoomed")
        except Exception:
            pass

        # ====== ESTILO GERAL ======
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=24)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        # ====== BARRA SUPERIOR (nav + usuário logado) ======
        nav_bar = tk.Frame(self, bg="#1f1f1f")
        nav_bar.pack(fill="x")

        # lado ESQUERDO: botões de navegação
        left_nav = tk.Frame(nav_bar, bg="#1f1f1f")
        left_nav.pack(side="left", padx=8, pady=6)

        self.nav_buttons = {}

        def make_nav_btn(nome_pagina: str, texto: str):
            btn = tk.Button(
                left_nav,
                text=texto,
                font=("Segoe UI", 10, "bold"),
                fg="#ffffff",
                bg="#3a3a3a",
                activeforeground="#ffffff",
                activebackground="#575757",
                bd=0,
                padx=16,
                pady=8,
                cursor="hand2",
                relief="flat",
                command=lambda n=nome_pagina: self.show_page(n),
            )
            btn.pack(side="left", padx=(4, 4))
            self.nav_buttons[nome_pagina] = btn

        make_nav_btn("pdv", "PDV")
        make_nav_btn("estoque", "Estoque")     # <- era 'Produtos'
        make_nav_btn("clientes", "Clientes")
        make_nav_btn("vendas", "Vendas")

        # lado DIREITO: info do usuário logado
        right_nav = tk.Frame(nav_bar, bg="#1f1f1f")
        right_nav.pack(side="right", padx=12, pady=6)

        tk.Label(
            right_nav,
            text=f"Usuário: {self.current_user.get('username','')}",
            bg="#1f1f1f",
            fg="#cccccc",
            font=("Segoe UI", 10),
            pady=4,
        ).pack(side="right")

        # ====== ÁREA DE CONTEÚDO ======
        self.content = tk.Frame(self, bg="#dcd7c6")  # só pra dar leve contraste
        self.content.pack(fill="both", expand=True)

        # cria as páginas do app
        self.pages = {
            "pdv": PDVFrame(self.content),
            "estoque": ProdutosFrame(self.content),   # <- botão Estoque abre ProdutosFrame
            "clientes": ClientesFrame(self.content),
            "vendas": VendasFrame(self.content),
        }

        # posiciona todas no mesmo "slot"
        for p in self.pages.values():
            p.place(x=0, y=0, relwidth=1, relheight=1)

        self.active_page = None
        self.show_page("pdv")

    def show_page(self, name: str):
        if self.active_page and self.active_page in self.pages:
            old_frame = self.pages[self.active_page]
            old_frame.place_forget()

        frame = self.pages[name]
        frame.place(x=0, y=0, relwidth=1, relheight=1)
        self.active_page = name

        # botão ativo fica azul
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.config(bg="#007acc", activebackground="#007acc")
            else:
                btn.config(bg="#3a3a3a", activebackground="#575757")
