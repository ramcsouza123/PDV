import tkinter as tk
from tkinter import ttk, messagebox
from models import list_clientes, add_cliente, update_cliente
from utils import money

class ClientesFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=8)
        self.build()

    def build(self):
        top = ttk.Frame(self)
        top.pack(fill="x")
        ttk.Label(top, text="Buscar:").pack(side="left")
        self.ent_busca = ttk.Entry(top, width=30)
        self.ent_busca.pack(side="left", padx=6)
        ttk.Button(top, text="Filtrar", command=self.refresh).pack(side="left")
        ttk.Button(top, text="Novo", command=self.novo).pack(side="left", padx=(10, 0))

        cols = ("id", "nome", "telefone", "limite_credito", "ativo", "obs")
        headers = [
            ("id", "ID", 40, "center"),
            ("nome", "Nome", 220, "w"),
            ("telefone", "Telefone", 140, "w"),
            ("limite_credito", "Limite Disp.", 110, "e"),
            ("ativo", "Ativo", 60, "center"),
            ("obs", "Observação", 240, "w"),
        ]
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=12)
        for col, text, w, anc in headers:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor=anc)

        self.tree.pack(fill="both", expand=True, pady=6)
        self.tree.bind("<Double-1>", lambda e: self.editar())

        btns = ttk.Frame(self)
        btns.pack(fill="x")
        ttk.Button(btns, text="Editar", command=self.editar).pack(side="left")

        self.refresh()

    def refresh(self):
        busca = self.ent_busca.get().strip()
        for i in self.tree.get_children():
            self.tree.delete(i)
        for r in list_clientes(busca, somente_ativos=False):
            lim = float(r.get("limite_credito") or 0)
            ativo_txt = "Sim" if int(r.get("ativo") or 1) == 1 else "Não"
            self.tree.insert(
                "",
                "end",
                iid=str(r["id"]),
                values=(
                    r["id"],
                    r["nome"],
                    r.get("telefone") or "",
                    money(lim),
                    ativo_txt,
                    r.get("observacao") or "",
                ),
            )

    def _form_cliente(self, data=None):
        win = tk.Toplevel(self)
        win.title("Cliente")
        win.resizable(False, False)
        frm = ttk.Frame(win, padding=10)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Nome").grid(row=0, column=0, sticky="w")
        ent_nome = ttk.Entry(frm, width=40)
        ent_nome.grid(row=0, column=1, pady=2)

        ttk.Label(frm, text="Telefone").grid(row=1, column=0, sticky="w")
        ent_tel = ttk.Entry(frm, width=20)
        ent_tel.grid(row=1, column=1, pady=2, sticky="w")

        ttk.Label(frm, text="Limite crédito").grid(row=2, column=0, sticky="w")
        ent_lim = ttk.Entry(frm, width=12)
        ent_lim.grid(row=2, column=1, pady=2, sticky="w")

        ttk.Label(frm, text="Ativo").grid(row=3, column=0, sticky="w")
        ativo_var = tk.IntVar(value=1)
        chk_ativo = ttk.Checkbutton(frm, variable=ativo_var)
        chk_ativo.grid(row=3, column=1, sticky="w", pady=2)

        ttk.Label(frm, text="Observação").grid(row=4, column=0, sticky="nw")
        txt_obs = tk.Text(frm, width=40, height=4)
        txt_obs.grid(row=4, column=1, pady=2)

        if data:
            ent_nome.insert(0, data["nome"])
            ent_tel.insert(0, data.get("telefone") or "")
            ent_lim.insert(0, str(data.get("limite_credito") or 0))
            ativo_var.set(1 if data.get("ativo", 1) in (1, "1", True) else 0)
            txt_obs.insert("1.0", data.get("observacao") or "")

        def on_ok():
            if not ent_nome.get().strip():
                messagebox.showwarning("Atenção", "Nome é obrigatório.")
                return
            payload = {
                "nome": ent_nome.get().strip(),
                "telefone": ent_tel.get().strip(),
                "limite_credito": float(ent_lim.get() or 0),
                "ativo": int(ativo_var.get()),
                "observacao": txt_obs.get("1.0", "end").strip(),
            }
            if data:
                update_cliente(data["id"], payload)
            else:
                add_cliente(payload)
            win.destroy()
            self.refresh()

        ttk.Button(frm, text="Salvar", command=on_ok).grid(
            row=5, column=0, columnspan=2, pady=8, sticky="ew"
        )
        win.transient(self)
        win.grab_set()
        self.wait_window(win)

    def _selected(self):
        sel = self.tree.selection()
        if not sel:
            return None
        vals = self.tree.item(sel[0], "values")

        # vals[3] é tipo "R$ 10.000,00" → vamos limpar pra voltar pra número
        def parse_limite(s: str) -> float:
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

        return {
            "id": int(vals[0]),
            "nome": vals[1],
            "telefone": vals[2],
            "limite_credito": parse_limite(vals[3]),
            "ativo": 1 if vals[4] == "Sim" else 0,
            "observacao": vals[5],
        }

    def novo(self):
        self._form_cliente(None)

    def editar(self):
        data = self._selected()
        if not data:
            messagebox.showinfo("Info", "Selecione um cliente.")
            return
        self._form_cliente(data)
