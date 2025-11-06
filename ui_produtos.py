import tkinter as tk
from tkinter import ttk, messagebox
from models import list_produtos, add_produto, update_produto, delete_produto, next_codigo_produto
from utils import money

class ProdutosFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()

    def build(self):
        # Barra de busca e botões
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="Buscar:").pack(side="left")
        self.ent_busca = ttk.Entry(top, width=30)
        self.ent_busca.pack(side="left", padx=6)
        ttk.Button(top, text="Filtrar", command=self.refresh).pack(side="left")
        ttk.Button(top, text="Novo", command=self.novo).pack(side="left", padx=(10, 0))

        # Tabela de produtos
        cols = ("id", "codigo", "nome", "categoria", "custo", "preco", "estoque", "estoque_min")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=12)
        headers = [
            ("id", "ID", 40, "center"),
            ("codigo", "Código", 70, "center"),
            ("nome", "Nome", 220, "w"),
            ("categoria", "Categoria", 120, "w"),
            ("custo", "Custo", 90, "e"),
            ("preco", "Preço", 90, "e"),
            ("estoque", "Estoque", 80, "center"),
            ("estoque_min", "Min", 70, "center"),
        ]
        for col, text, w, anc in headers:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor=anc)

        self.tree.pack(fill="both", expand=True, pady=6)
        self.tree.bind("<Double-1>", lambda e: self.editar())

        # Botões de ação
        btns = ttk.Frame(self)
        btns.pack(fill="x")
        ttk.Button(btns, text="Editar", command=self.editar).pack(side="left")
        ttk.Button(btns, text="Excluir", command=self.excluir).pack(side="left", padx=6)

        self.refresh()

    def refresh(self):
        busca = self.ent_busca.get().strip()
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in list_produtos(busca):
            self.tree.insert(
                "",
                "end",
                iid=str(r["id"]),
                values=(
                    r["id"],
                    r["codigo"],
                    r["nome"],
                    r.get("categoria") or "",
                    money(r.get("custo") or 0),
                    money(r["preco"]),
                    r.get("estoque") or 0,
                    r.get("estoque_min") or 0,
                ),
            )

    def _form_produto(self, data=None):
        win = tk.Toplevel(self)
        win.title("Produto")
        win.resizable(False, False)
        frm = ttk.Frame(win, padding=10)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Código").grid(row=0, column=0, sticky="w")
        ent_codigo = ttk.Entry(frm, width=12)
        ent_codigo.grid(row=0, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Nome").grid(row=1, column=0, sticky="w")
        ent_nome = ttk.Entry(frm, width=40)
        ent_nome.grid(row=1, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Categoria").grid(row=2, column=0, sticky="w")
        ent_categoria = ttk.Entry(frm, width=30)
        ent_categoria.grid(row=2, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Custo").grid(row=3, column=0, sticky="w")
        ent_custo = ttk.Entry(frm, width=12)
        ent_custo.grid(row=3, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Preço").grid(row=4, column=0, sticky="w")
        ent_preco = ttk.Entry(frm, width=12)
        ent_preco.grid(row=4, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Estoque").grid(row=5, column=0, sticky="w")
        ent_estoque = ttk.Entry(frm, width=12)
        ent_estoque.grid(row=5, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Estoque Mínimo").grid(row=6, column=0, sticky="w")
        ent_min = ttk.Entry(frm, width=12)
        ent_min.grid(row=6, column=1, sticky="w", pady=2)

        if data is None:
            ent_codigo.insert(0, next_codigo_produto())
        else:
            ent_codigo.insert(0, data["codigo"])
            ent_nome.insert(0, data["nome"])
            ent_categoria.insert(0, data.get("categoria") or "")
            ent_custo.insert(0, str(data.get("custo") or 0))
            ent_preco.insert(0, str(data["preco"]))
            ent_estoque.insert(0, str(data.get("estoque") or 0))
            ent_min.insert(0, str(data.get("estoque_min") or 0))

        def on_ok():
            try:
                payload = {
                    "codigo": ent_codigo.get().strip(),
                    "nome": ent_nome.get().strip(),
                    "categoria": ent_categoria.get().strip(),
                    "custo": float(ent_custo.get() or 0),
                    "preco": float(ent_preco.get() or 0),
                    "estoque": int(ent_estoque.get() or 0),
                    "estoque_min": int(ent_min.get() or 0),
                }
                if not payload["codigo"] or not payload["nome"]:
                    messagebox.showwarning("Atenção", "Preencha Código e Nome.")
                    return
                win.destroy()
                if data is None:
                    add_produto(payload)
                else:
                    update_produto(data["id"], payload)
                self.refresh()
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ttk.Button(frm, text="Salvar", command=on_ok).grid(
            row=7, column=0, columnspan=2, pady=8, sticky="ew"
        )

        win.transient(self)
        win.grab_set()
        self.wait_window(win)

    def _parse_money_to_float(self, s: str) -> float:
        """
        Converte 'R$ 120,00' -> 120.00
        """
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

    def _selected_row_data(self):
        sel = self.tree.selection()
        if not sel:
            return None
        vals = self.tree.item(sel[0], "values")
        return {
            "id": int(vals[0]),
            "codigo": vals[1],
            "nome": vals[2],
            "categoria": vals[3],
            "custo": self._parse_money_to_float(vals[4]),
            "preco": self._parse_money_to_float(vals[5]),
            "estoque": int(vals[6]),
            "estoque_min": int(vals[7]),
        }

    def novo(self):
        self._form_produto(None)

    def editar(self):
        data = self._selected_row_data()
        if not data:
            messagebox.showinfo("Info", "Selecione um produto.")
            return
        self._form_produto(data)

    def excluir(self):
        data = self._selected_row_data()
        if not data:
            messagebox.showinfo("Info", "Selecione um produto.")
            return
        if not messagebox.askyesno("Confirmar", f"Excluir o produto '{data['nome']}'?"):
            return
        ok = delete_produto(data["id"])
        if not ok:
            messagebox.showwarning(
                "Atenção", "Não é possível excluir produto já utilizado em venda."
            )
        self.refresh()
