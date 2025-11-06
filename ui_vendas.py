import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from models import listar_vendas_de, itens_da_venda, cancelar_venda_do_dia, get_venda
from utils import money

class VendaDetalheWindow(tk.Toplevel):
    def __init__(self, master, venda: dict, itens: list[dict]):
        super().__init__(master)
        self.title(f"Detalhes da venda #{venda['id']}")
        self.geometry("700x500")
        self.resizable(False, False)

        # fundo geral
        container = tk.Frame(self, bg="#f0f0f0", padx=12, pady=12)
        container.pack(fill="both", expand=True)

        # CABEÇALHO
        header = tk.Frame(container, bg="#1f1f1f", padx=10, pady=8)
        header.pack(fill="x")

        tk.Label(
            header,
            text=f"Venda #{venda['id']} - {venda['status']}",
            bg="#1f1f1f",
            fg="#ffffff",
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        ).pack(side="left")

        tk.Label(
            header,
            text=venda["data"],
            bg="#1f1f1f",
            fg="#cccccc",
            font=("Segoe UI", 10),
            anchor="e",
        ).pack(side="right")

        # INFO PRINCIPAL
        info_box = tk.Frame(container, bg="#f0f0f0")
        info_box.pack(fill="x", pady=(10, 6))

        # linha 1
        row1 = tk.Frame(info_box, bg="#f0f0f0")
        row1.pack(fill="x", pady=2)

        tk.Label(
            row1,
            text=f"Cliente: {venda.get('cliente_id') or ''} - {venda.get('cliente_nome') or ''}",
            bg="#f0f0f0",
            fg="#000000",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        tk.Label(
            row1,
            text=f"Pagamento: {venda['forma_pagamento']}",
            bg="#f0f0f0",
            fg="#000000",
            font=("Segoe UI", 10),
        ).pack(side="right")

        # linha 2
        row2 = tk.Frame(info_box, bg="#f0f0f0")
        row2.pack(fill="x", pady=2)

        tk.Label(
            row2,
            text=f"Desconto: {money(float(venda.get('desconto') or 0))}",
            bg="#f0f0f0",
            fg="#000000",
            font=("Segoe UI", 10),
        ).pack(side="left")

        tk.Label(
            row2,
            text=f"Total final: {money(float(venda['total']))}",
            bg="#f0f0f0",
            fg="#000000",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="right")

        # OBSERVAÇÃO
        obs_box = tk.LabelFrame(container, text="Observação / IMEI / Nota interna", padx=6, pady=6)
        obs_box.pack(fill="x", pady=(10, 8))

        txt_obs = tk.Text(obs_box, height=3, wrap="word")
        txt_obs.pack(fill="x")
        txt_obs.insert("1.0", venda.get("observacao") or "")
        txt_obs.config(state="disabled")

        # ITENS
        itens_box = ttk.LabelFrame(container, text="Itens da venda")
        itens_box.pack(fill="both", expand=True)

        tree = ttk.Treeview(
            itens_box,
            columns=("codigo", "nome", "qtd", "preco", "subtotal"),
            show="headings",
            height=8,
        )

        headers_itens = [
            ("codigo", "Código", 80, "center"),
            ("nome", "Descrição", 260, "w"),
            ("qtd", "Qtd", 60, "center"),
            ("preco", "Preço", 110, "center"),
            ("subtotal", "Subtotal", 110, "center"),
        ]
        for col, text, w, anc in headers_itens:
            tree.heading(col, text=text)
            tree.column(col, width=w, anchor=anc)

        scroll_y = ttk.Scrollbar(itens_box, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)

        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")

        itens_box.rowconfigure(0, weight=1)
        itens_box.columnconfigure(0, weight=1)

        for it in itens:
            tree.insert(
                "",
                "end",
                values=(
                    it["codigo"],
                    it["nome"],
                    it["quantidade"],
                    money(float(it["preco_unit"])),
                    money(float(it["subtotal"])),
                ),
            )

        # FECHAR
        footer = tk.Frame(container, bg="#f0f0f0")
        footer.pack(fill="x", pady=(8, 0))

        ttk.Button(footer, text="Fechar", command=self.destroy).pack(side="right")

class VendasFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Button(top, text="Atualizar (Hoje)", command=self.refresh).pack(side="left")
        ttk.Button(
            top,
            text="Cancelar venda selecionada (se for de hoje)",
            command=self.cancelar,
        ).pack(side="left", padx=8)

        cols = ("id", "data", "total", "desconto", "pagamento", "cliente", "status")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=10)

        headers = [
            ("id", "ID", 60, "center"),
            ("data", "Data/Hora", 160, "center"),
            ("total", "Total", 110, "center"),
            ("desconto", "Desc.", 90, "center"),
            ("pagamento", "Pagamento", 120, "center"),
            ("cliente", "Cliente", 220, "w"),
            ("status", "Status", 100, "center"),
        ]

        for col, text, w, anc in headers:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor=anc)

        self.tree.pack(fill="both", expand=True, pady=6)

        # Selecionou -> carrega itens
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.refresh_itens())
        # Duplo clique -> abre popup de detalhes
        self.tree.bind("<Double-1>", lambda e: self.abrir_detalhe())

        # Itens da venda (preview embaixo)
        itens_box = ttk.LabelFrame(self, text="Itens da venda")
        itens_box.pack(fill="both", expand=True)

        self.tree_itens = ttk.Treeview(
            itens_box,
            columns=("codigo", "nome", "qtd", "preco", "subtotal"),
            show="headings",
            height=8,
        )
        headers_itens = [
            ("codigo", "Código", 80, "center"),
            ("nome", "Nome", 260, "w"),
            ("qtd", "Qtd", 60, "center"),
            ("preco", "Preço", 110, "center"),
            ("subtotal", "Subtotal", 110, "center"),
        ]
        for col, text, w, anc in headers_itens:
            self.tree_itens.heading(col, text=text)
            self.tree_itens.column(col, width=w, anchor=anc)

        self.tree_itens.pack(fill="both", expand=True)

        self.refresh()

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        vendas = listar_vendas_de(date.today())

        for v in vendas:
            total_fmt = money(float(v["total"]))
            desc_fmt = money(float(v.get("desconto") or 0))

            cid = v.get("cliente_id") or ""
            cnome = v.get("cliente_nome") or ""
            cliente_texto = f"{cid} - {cnome}" if cid else ""

            self.tree.insert(
                "",
                "end",
                iid=str(v["id"]),
                values=(
                    v["id"],
                    v["data"],
                    total_fmt,
                    desc_fmt,
                    v["forma_pagamento"],
                    cliente_texto,
                    v["status"],
                ),
            )
        self.refresh_itens()

    def refresh_itens(self):
        for i in self.tree_itens.get_children():
            self.tree_itens.delete(i)
        sel = self.tree.selection()
        if not sel:
            return
        venda_id = int(sel[0])
        for it in itens_da_venda(venda_id):
            self.tree_itens.insert(
                "",
                "end",
                values=(
                    it["codigo"],
                    it["nome"],
                    it["quantidade"],
                    money(float(it["preco_unit"])),
                    money(float(it["subtotal"])),
                ),
            )

    def abrir_detalhe(self):
        sel = self.tree.selection()
        if not sel:
            return
        venda_id = int(sel[0])

        venda = get_venda(venda_id)
        if venda is None:
            messagebox.showerror("Erro", "Não consegui carregar detalhes da venda.")
            return

        itens = itens_da_venda(venda_id)

        # abre janelinha popup
        VendaDetalheWindow(self, venda, itens)

    def cancelar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione uma venda.")
            return
        venda_id = int(sel[0])
        if not messagebox.askyesno("Confirmar", f"Cancelar a venda #{venda_id}?"):
            return
        ok = cancelar_venda_do_dia(venda_id)
        if not ok:
            messagebox.showwarning(
                "Atenção",
                "Só é possível cancelar vendas do próprio dia e que estejam concluídas.",
            )
        self.refresh()
