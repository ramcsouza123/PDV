import tkinter as tk
from tkinter import ttk, messagebox
from models import list_produtos, list_clientes, criar_venda
from utils import money

class PDVFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)

        # carrinho = [{produto_id,codigo,nome,quantidade,preco_unit}]
        self.carrinho = []

        # usado pra mostrar destaque do último item inserido
        self.last_item_qty = 0
        self.last_item_price = 0.0
        self.last_item_subtotal = 0.0

        self.build()

    def build(self):
        # =========================
        # BLOCO DE INPUT GRANDE (digitar produto / qtd)
        # =========================
        input_panel = tk.Frame(
            self,
            bg="#efefef",
            bd=2,
            relief="groove",
            padx=10,
            pady=8,
        )
        input_panel.pack(fill="x", pady=(0, 6))

        tk.Label(
            input_panel,
            text="Digite o código ou nome do produto e clique em Buscar. Depois selecione e clique em Adicionar.",
            bg="#efefef",
            fg="#000000",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 6))

        tk.Label(
            input_panel,
            text="Produto:",
            bg="#efefef",
            fg="#000000",
            font=("Segoe UI", 10),
        ).grid(row=1, column=0, sticky="e")

        self.ent_busca_big = tk.Entry(
            input_panel,
            font=("Segoe UI", 12),
            width=40,
        )
        self.ent_busca_big.grid(row=1, column=1, sticky="w", padx=(4, 10))
        # ENTER no campo produto => Buscar
        self.ent_busca_big.bind("<Return>", lambda e: self.refresh_produtos())

        tk.Label(
            input_panel,
            text="Qtd:",
            bg="#efefef",
            fg="#000000",
            font=("Segoe UI", 10),
        ).grid(row=1, column=2, sticky="e", padx=(0, 4))

        self.ent_qtd_big = tk.Entry(
            input_panel,
            font=("Segoe UI", 12),
            width=4,
        )
        self.ent_qtd_big.insert(0, "1")
        self.ent_qtd_big.grid(row=1, column=3, sticky="w")
        # ENTER no campo qtd => adicionar
        self.ent_qtd_big.bind("<Return>", lambda e: self.add_item())

        ttk.Button(
            input_panel,
            text="Buscar",
            command=self.refresh_produtos,
        ).grid(row=1, column=4, sticky="w", padx=(10, 4))

        ttk.Button(
            input_panel,
            text="Adicionar",
            command=self.add_item,
        ).grid(row=1, column=5, sticky="w")

        # =========================
        # LISTA DE PRODUTOS ENCONTRADOS
        # =========================
        prod_frame = ttk.LabelFrame(self, text="Produtos")
        prod_frame.pack(fill="both", expand=False)

        self.tree_prod = ttk.Treeview(
            prod_frame,
            columns=("id", "codigo", "nome", "preco", "estoque"),
            show="headings",
            height=5,
        )

        headers_prod = [
            ("id", "ID", 60, "center"),
            ("codigo", "Código", 80, "center"),
            ("nome", "Nome", 260, "w"),
            ("preco", "Preço", 120, "center"),
            ("estoque", "Estoque", 80, "center"),
        ]
        for col, text, w, anc in headers_prod:
            self.tree_prod.heading(col, text=text)
            self.tree_prod.column(col, width=w, anchor=anc)

        scroll_y_prod = ttk.Scrollbar(
            prod_frame, orient="vertical", command=self.tree_prod.yview
        )
        self.tree_prod.configure(yscrollcommand=scroll_y_prod.set)

        self.tree_prod.grid(row=0, column=0, sticky="nsew")
        scroll_y_prod.grid(row=0, column=1, sticky="ns")

        prod_frame.rowconfigure(0, weight=1)
        prod_frame.columnconfigure(0, weight=1)

        # ENTER na lista => adicionar item
        self.tree_prod.bind("<Return>", lambda e: self.add_item())

        # =========================
        # ÁREA DO MEIO (visor à esq. + carrinho e rodapé à dir.)
        # =========================
        middle_area = ttk.Frame(self)
        middle_area.pack(fill="both", expand=True, pady=(8, 0))

        # ---- painel ESQUERDO (visor do item atual)
        left_panel = tk.Frame(
            middle_area,
            bg="#d9d9d9",
            bd=2,
            relief="groove",
            padx=12,
            pady=12,
        )
        left_panel.pack(side="left", fill="y")

        tk.Label(
            left_panel,
            text="Quantidade",
            bg="#d9d9d9",
            fg="#000000",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(anchor="w")
        self.lbl_qty_big = tk.Label(
            left_panel,
            text="1",
            bg="#ffffff",
            fg="#000000",
            font=("Segoe UI", 20, "bold"),
            bd=1,
            relief="sunken",
            padx=10,
            pady=5,
            anchor="center",
            width=8,
        )
        self.lbl_qty_big.pack(fill="x", pady=(0, 12))

        tk.Label(
            left_panel,
            text="Preço Unitário",
            bg="#d9d9d9",
            fg="#000000",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(anchor="w")
        self.lbl_price_big = tk.Label(
            left_panel,
            text="R$ 0,00",
            bg="#ffffff",
            fg="#000000",
            font=("Segoe UI", 20, "bold"),
            bd=1,
            relief="sunken",
            padx=10,
            pady=5,
            anchor="center",
            width=12,
        )
        self.lbl_price_big.pack(fill="x", pady=(0, 12))

        tk.Label(
            left_panel,
            text="Subtotal (item)",
            bg="#d9d9d9",
            fg="#000000",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(anchor="w")
        self.lbl_itemsubtotal_big = tk.Label(
            left_panel,
            text="R$ 0,00",
            bg="#ffffff",
            fg="#000000",
            font=("Segoe UI", 20, "bold"),
            bd=1,
            relief="sunken",
            padx=10,
            pady=5,
            anchor="center",
            width=12,
        )
        self.lbl_itemsubtotal_big.pack(fill="x", pady=(0, 20))

        tk.Frame(left_panel, bg="#b0b0b0", height=2).pack(fill="x", pady=(0, 10))

        # ---- painel DIREITO (carrinho + rodapé)
        right_panel = ttk.Frame(middle_area)
        right_panel.pack(side="left", fill="both", expand=True, padx=(8, 0))

        # tabela carrinho
        carrinho_frame = ttk.LabelFrame(right_panel, text="Carrinho")
        carrinho_frame.grid(row=0, column=0, sticky="nsew")

        self.tree_cart = ttk.Treeview(
            carrinho_frame,
            columns=("codigo", "nome", "qtd", "preco", "subtotal"),
            show="headings",
            height=10,
        )

        headers_cart = [
            ("codigo", "Código", 80, "center"),
            ("nome", "Descrição", 260, "w"),
            ("qtd", "Qtd", 60, "center"),
            ("preco", "Preço", 110, "center"),
            ("subtotal", "Subtotal", 110, "center"),
        ]
        for col, text, w, anc in headers_cart:
            self.tree_cart.heading(col, text=text)
            self.tree_cart.column(col, width=w, anchor=anc)

        scroll_y_cart = ttk.Scrollbar(
            carrinho_frame, orient="vertical", command=self.tree_cart.yview
        )
        self.tree_cart.configure(yscrollcommand=scroll_y_cart.set)

        self.tree_cart.grid(row=0, column=0, sticky="nsew")
        scroll_y_cart.grid(row=0, column=1, sticky="ns")

        carrinho_frame.rowconfigure(0, weight=1)
        carrinho_frame.columnconfigure(0, weight=1)

        # rodapé (total + desconto + pgto + cliente + obs)
        pay_footer = ttk.Frame(right_panel)
        pay_footer.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        pay_footer.columnconfigure(0, weight=1)

        # LINHA 1: TOTAL + FINALIZAR
        top_line = ttk.Frame(pay_footer)
        top_line.pack(fill="x")

        self.lbl_total_bigline = tk.Label(
            top_line,
            text="TOTAL: R$ 0,00",
            font=("Segoe UI", 16, "bold"),
            fg="#000000",
            anchor="w",
        )
        self.lbl_total_bigline.pack(side="left")

        self.btn_finalizar = tk.Button(
            top_line,
            text="FINALIZAR VENDA",
            font=("Segoe UI", 11, "bold"),
            fg="#ffffff",
            bg="#28a745",
            activeforeground="#ffffff",
            activebackground="#218838",
            padx=16,
            pady=6,
            bd=0,
            cursor="hand2",
            command=self.finalizar,
        )
        self.btn_finalizar.pack(side="right")

        # LINHA 2: Desconto / Pagamento / Cliente / Atualizar / Remover item
        info_line = ttk.Frame(pay_footer)
        info_line.pack(fill="x", pady=(8, 0))

        ttk.Label(info_line, text="Desconto R$:").grid(
            row=0, column=0, sticky="e"
        )
        self.ent_desc = ttk.Entry(info_line, width=8)
        self.ent_desc.insert(0, "0")
        self.ent_desc.grid(row=0, column=1, sticky="w", padx=(4, 12))
        # ENTER no desconto => recalcula total
        self.ent_desc.bind("<Return>", lambda e: self._recalc_total())
        # sair do campo também recalcula
        self.ent_desc.bind("<FocusOut>", lambda e: self._recalc_total())

        ttk.Label(info_line, text="Pagamento:").grid(
            row=0, column=2, sticky="e"
        )
        self.cmb_pg = ttk.Combobox(
            info_line,
            values=["Dinheiro", "Cartão", "PIX", "A prazo"],
            width=12,
            state="readonly",
        )
        self.cmb_pg.set("Dinheiro")
        self.cmb_pg.grid(row=0, column=3, sticky="w", padx=(4, 12))

        ttk.Label(info_line, text="Cliente:").grid(
            row=0, column=4, sticky="e"
        )
        self.cmb_cli = ttk.Combobox(info_line, values=[], width=30, state="readonly")
        self.cmb_cli.grid(row=0, column=5, sticky="w", padx=(4, 6))

        ttk.Button(
            info_line,
            text="Atualizar clientes",
            command=self._load_clientes,
        ).grid(row=0, column=6, sticky="w", padx=(0, 12))

        ttk.Button(
            info_line,
            text="Remover item selecionado",
            command=self.remover_item,
        ).grid(row=0, column=7, sticky="e")

        # LINHA 3: Observação
        obs_line = ttk.Frame(pay_footer)
        obs_line.pack(fill="x", pady=(8, 0))
        ttk.Label(obs_line, text="Observação:").pack(anchor="w")
        self.txt_obs = tk.Text(obs_line, height=2)
        self.txt_obs.pack(fill="x")

        right_panel.rowconfigure(0, weight=1)
        right_panel.columnconfigure(0, weight=1)

        # carrega dados iniciais
        self._load_clientes()
        self.refresh_produtos()
        self._recalc_total()

    # =========================
    # Funções internas
    # =========================

    def _load_clientes(self):
        clientes = list_clientes("", True)
        self.cmb_cli["values"] = [f"{c['id']} - {c['nome']}" for c in clientes]

    def refresh_produtos(self):
        termo = self.ent_busca_big.get().strip()
        for i in self.tree_prod.get_children():
            self.tree_prod.delete(i)
        for p in list_produtos(termo):
            self.tree_prod.insert(
                "",
                "end",
                iid=str(p["id"]),
                values=(
                    p["id"],
                    p["codigo"],
                    p["nome"],
                    money(float(p["preco"])),
                    p.get("estoque") or 0,
                ),
            )

    def _parse_money_to_float(self, s: str) -> float:
        raw = (
            s.replace("R$", "")
            .replace("r$", "")
            .replace(" ", "")
            .replace(".", "")
            .replace(",", ".")
        )
        try:
            return float(raw)
        except Exception:
            return 0.0

    def _recalc_total(self):
        # soma carrinho
        total = sum(
            item["quantidade"] * float(item["preco_unit"]) for item in self.carrinho
        )
        # desconto
        try:
            desc = float(self.ent_desc.get() or 0)
        except Exception:
            desc = 0
        total_liquido = max(0.0, total - desc)

        # atualiza label grandona
        self.lbl_total_bigline.config(text=f"TOTAL: {money(total_liquido)}")

    def _update_left_panel_preview(self):
        self.lbl_qty_big.config(text=str(self.last_item_qty or 0))
        self.lbl_price_big.config(text=money(self.last_item_price or 0))
        self.lbl_itemsubtotal_big.config(text=money(self.last_item_subtotal or 0))

    def add_item(self):
        sel = self.tree_prod.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um produto na lista acima.")
            return

        try:
            qtd = int(self.ent_qtd_big.get() or 1)
            if qtd <= 0:
                raise ValueError()
        except Exception:
            messagebox.showwarning("Atenção", "Quantidade inválida.")
            return

        vals = self.tree_prod.item(sel[0], "values")
        pid = int(vals[0])
        codigo = vals[1]
        nome = vals[2]
        preco_float = self._parse_money_to_float(vals[3])
        estoque_disp = int(vals[4])

        if qtd > estoque_disp:
            messagebox.showwarning(
                "Atenção",
                f"Estoque insuficiente. Disponível: {estoque_disp}",
            )
            return

        # se já existe no carrinho, soma
        found = False
        for it in self.carrinho:
            if it["produto_id"] == pid:
                if it["quantidade"] + qtd > estoque_disp:
                    messagebox.showwarning(
                        "Atenção", "Quantidade excede o estoque."
                    )
                    return
                it["quantidade"] += qtd
                found = True
                break
        if not found:
            self.carrinho.append(
                {
                    "produto_id": pid,
                    "codigo": codigo,
                    "nome": nome,
                    "quantidade": qtd,
                    "preco_unit": preco_float,
                }
            )

        self.last_item_qty = qtd
        self.last_item_price = preco_float
        self.last_item_subtotal = qtd * preco_float

        self._refresh_cart()

    def _refresh_cart(self):
        for i in self.tree_cart.get_children():
            self.tree_cart.delete(i)

        for it in self.carrinho:
            subtotal = it["quantidade"] * float(it["preco_unit"])
            self.tree_cart.insert(
                "",
                "end",
                iid=it["codigo"],
                values=(
                    it["codigo"],
                    it["nome"],
                    it["quantidade"],
                    money(float(it["preco_unit"])),
                    money(subtotal),
                ),
            )

        self._recalc_total()
        self._update_left_panel_preview()

    def remover_item(self):
        sel = self.tree_cart.selection()
        if not sel:
            return
        cod = self.tree_cart.item(sel[0], "values")[0]
        self.carrinho = [x for x in self.carrinho if x["codigo"] != cod]
        self._refresh_cart()

    def finalizar(self):
        if not self.carrinho:
            messagebox.showinfo("Info", "Carrinho vazio.")
            return

        forma = self.cmb_pg.get()
        obs = self.txt_obs.get("1.0", "end").strip()

        try:
            desconto = float(self.ent_desc.get() or 0)
        except Exception:
            desconto = 0

        cliente_id = None
        if forma == "A prazo":
            if not self.cmb_cli.get():
                messagebox.showwarning(
                    "Atenção",
                    "Selecione um cliente para venda 'A prazo'.",
                )
                return
            try:
                cliente_id = int(self.cmb_cli.get().split(" - ")[0])
            except Exception:
                messagebox.showwarning("Atenção", "Cliente inválido.")
                return

        try:
            venda_id = criar_venda(
                self.carrinho, desconto, forma, cliente_id, obs
            )
        except Exception as e:
            messagebox.showerror("Erro ao finalizar", str(e))
            return

        messagebox.showinfo("Sucesso", f"Venda #{venda_id} concluída!")

        self.carrinho.clear()
        self.last_item_qty = 0
        self.last_item_price = 0
        self.last_item_subtotal = 0

        self._refresh_cart()
        self.refresh_produtos()
        self.ent_desc.delete(0, "end")
        self.ent_desc.insert(0, "0")
        self.txt_obs.delete("1.0", "end")
