#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont
from typing import Optional, Dict, Any, List

from process_context import ProcessContext
import process_logic as logic
import os

# Estilos y colores 
ACCENT = "#2E86AB"
ACCENT_DARK = "#1F5A75"
CARD_BG = "#FFFFFF"
PAGE_BG = "#F4F7FA"
SIDEBAR_BG = "#F0F3F5"
TEXT_COLOR = "#222831"
PADDING = 12

STEP_NAMES = {
    "inicio": "Inicio",
    "recepcion": "Recepción",
    "verificacion": "Verificación",
    "decision_conforme": "Conformidad",
    "nc_reporte": "Reporte NC",
    "nc_clasificacion": "Clasificación",
    "nc_asignacion": "Asignación",
    "nc_registro": "Registro",
    "nc_almacenamiento": "Almacenamiento",
    "nc_solicitud": "Solicitud",
    "nc_disponible": "Disponibilidad",
    "nc_despacho": "Despacho",
    "con_reubicacion": "Reubicación",
    "con_pedido_espera": "Pedido en espera",
    "entrega_final": "Entrega final",
    "decision_entrega_tiempo": "Entrega a tiempo",
    "genera_reclamo": "Generar reclamo",
    "fin": "Fin",
}


class ProcessApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simulación - Operación Sistémica S.A.S.")
        self.geometry("1000x650")
        self.minsize(920, 600)

        self._configure_style()

        # Contexto y lógica
        self.ctx = ProcessContext()
        logic.inicio(self.ctx)

        # Layout: sidebar + content
        self.container = ttk.Frame(self, style="Page.TFrame", padding=(PADDING, PADDING))
        self.container.pack(fill=tk.BOTH, expand=True)

        # Sidebar
        self.sidebar = ttk.Frame(self.container, width=220, style="Sidebar.TFrame", padding=(8, 8))
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, PADDING))
        self.sidebar.pack_propagate(False)
        ttk.Label(self.sidebar, text="Pasos del proceso", style="SidebarHeader.TLabel").pack(anchor=tk.W, pady=(0, 8))
        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(0, 8))
        self.step_labels = {}
        for key in STEP_NAMES:
            lbl = ttk.Label(self.sidebar, text=STEP_NAMES[key], style="Step.TLabel", anchor=tk.W)
            lbl.pack(fill=tk.X, pady=2, padx=4)
            self.step_labels[key] = lbl
        ttk.Separator(self.sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(8, 8))

        # Quick actions in sidebar
        btn_frame = ttk.Frame(self.sidebar, style="Sidebar.TFrame")
        btn_frame.pack(fill=tk.X)
        ttk.Button(btn_frame, text="Ver inventario (tabla)", command=self.show_inventory_table, style="Secondary.TButton").pack(fill=tk.X, pady=(0, 6))
        ttk.Button(btn_frame, text="Reiniciar", command=self.reset_context, style="Secondary.TButton").pack(fill=tk.X)

        # Content area
        self.right = ttk.Frame(self.container, style="Card.TFrame")
        self.right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        header_frame = ttk.Frame(self.right, style="Card.TFrame")
        header_frame.pack(fill=tk.X)
        self.header_label = ttk.Label(header_frame, text="Diagrama de flujo - Simulación", style="Header.TLabel")
        self.header_label.pack(side=tk.LEFT, anchor=tk.W)
        self.sub_label = ttk.Label(header_frame, text="Seleccione una opción para comenzar", style="Sub.TLabel")
        self.sub_label.pack(side=tk.LEFT, padx=(12, 0))
        ttk.Separator(self.right, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(8, 12))

        self.content = ttk.Frame(self.right, style="Content.TFrame", padding=(8, 8))
        self.content.pack(fill=tk.BOTH, expand=True)

        # Footer navigation
        self.footer = ttk.Frame(self.right, style="Card.TFrame")
        self.footer.pack(fill=tk.X, pady=(12, 0))
        self.btn_back = ttk.Button(self.footer, text="← Atrás", command=self.on_back, style="Secondary.TButton")
        self.btn_next = ttk.Button(self.footer, text="Siguiente →", command=self.on_next, style="Primary.TButton")
        self.btn_summary = ttk.Button(self.footer, text="Mostrar Resumen", command=self.show_summary, style="Secondary.TButton")
        self.btn_back.pack(side=tk.LEFT)
        self.btn_next.pack(side=tk.LEFT, padx=(8, 0))
        self.btn_summary.pack(side=tk.RIGHT)

        # Navigation internals
        self.define_steps()
        self.step_stack = []
        self.current_step_id: Optional[str] = None
        self.next_step: Optional[str] = None

        # Start at "inicio"
        self.go_to("inicio")

    def _configure_style(self):
        style = ttk.Style(self)
        for th in ("clam", "alt", "default"):
            try:
                style.theme_use(th)
                break
            except Exception:
                pass

        self.font_header = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        self.font_sub = tkfont.Font(family="Segoe UI", size=10)
        self.font_normal = tkfont.Font(family="Segoe UI", size=11)
        self.font_small = tkfont.Font(family="Segoe UI", size=9)

        style.configure("Page.TFrame", background=PAGE_BG)
        style.configure("Sidebar.TFrame", background=SIDEBAR_BG)
        style.configure("Card.TFrame", background=CARD_BG, relief="flat")
        style.configure("Content.TFrame", background=CARD_BG)
        style.configure("Header.TLabel", background=CARD_BG, foreground=TEXT_COLOR, font=self.font_header)
        style.configure("Sub.TLabel", background=CARD_BG, foreground="#4a4f55", font=self.font_sub)
        style.configure("SidebarHeader.TLabel", background=SIDEBAR_BG, foreground=TEXT_COLOR, font=self.font_normal)
        style.configure("Step.TLabel", background=SIDEBAR_BG, foreground="#333333", font=self.font_small, padding=6)
        style.map("Primary.TButton",
                  foreground=[('active', 'white'), ('!disabled', 'white')],
                  background=[('active', ACCENT_DARK), ('!disabled', ACCENT)])
        style.configure("Primary.TButton", font=self.font_normal, padding=8, relief="flat", foreground="white", background=ACCENT)
        style.configure("Secondary.TButton", font=self.font_normal, padding=6, relief="flat", foreground="#333", background="#E8EEF2")
        style.configure("CardHeading.TLabel", background=CARD_BG, foreground=TEXT_COLOR, font=self.font_header)
        style.configure("CardText.TLabel", background=CARD_BG, foreground="#333333", font=self.font_normal, wraplength=640)

    def define_steps(self):
        self.steps = {
            "inicio": self.step_inicio,
            "recepcion": self.step_recepcion_mercancia,
            "verificacion": self.step_verificacion_documental,
            "decision_conforme": self.step_decision_producto_conforme,
            "nc_reporte": self.step_reporte_no_conformidad,
            "nc_clasificacion": self.step_clasificacion,
            "nc_asignacion": self.step_asignacion_ubicacion,
            "nc_registro": self.step_registro_inventario,
            "nc_almacenamiento": self.step_almacenamiento,
            "nc_solicitud": self.step_solicitud_pedido,
            "nc_disponible": self.step_decision_producto_disponible,
            "nc_despacho": self.step_despacho,
            "con_reubicacion": self.step_reubicacion_sobrestock,
            "con_pedido_espera": self.step_pedido_en_espera,
            "entrega_final": self.step_entrega_final,
            "decision_entrega_tiempo": self.step_decision_entrega_en_tiempo,
            "genera_reclamo": self.step_genera_inconformidad,
            "fin": self.step_fin,
        }

    def go_to(self, step_id: str):
        if step_id not in self.steps:
            messagebox.showerror("Error interno", f"Paso desconocido: {step_id}")
            return
        if self.current_step_id:
            self.step_stack.append(self.current_step_id)
        self.current_step_id = step_id
        for widget in self.content.winfo_children():
            widget.destroy()
        self.next_step = None
        try:
            self.steps[step_id]()
            self._update_sidebar_highlight()
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al renderizar el paso {step_id}:\n{e}")

    def on_back(self):
        if not self.step_stack:
            messagebox.showinfo("Atrás", "No hay paso anterior.")
            return
        prev = self.step_stack.pop()
        self.current_step_id = None
        self.go_to(prev)

    def on_next(self):
        if not self.next_step:
            messagebox.showwarning("Validación", "No se ha definido el siguiente paso. Complete los campos o use 'Resumen'.")
            return
        self.go_to(self.next_step)

    def _update_sidebar_highlight(self):
        for key, lbl in self.step_labels.items():
            if key == self.current_step_id:
                lbl.configure(background=ACCENT, foreground="white", font=self.font_sub)
            else:
                lbl.configure(background=SIDEBAR_BG, foreground="#333333", font=self.font_small)

    # -------------------------
    # Inicio: dos opciones
    # -------------------------
    def step_inicio(self):
        ttk.Label(self.content, text="INICIO", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Seleccione una opción:", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 8))
        btn_frame = ttk.Frame(self.content, style="Content.TFrame")
        btn_frame.pack(anchor=tk.W, pady=(6, 12))
        ttk.Button(btn_frame, text="Ver inventario ", command=self.show_inventory_table, style="Secondary.TButton").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_frame, text="Agregar entrada ", command=lambda: self.go_to("recepcion"), style="Primary.TButton").pack(side=tk.LEFT)
        ttk.Label(self.content, text="Ver inventario lee inventory_records.json y muestra una tabla; Agregar entrada inicia la simulación.", style="CardText.TLabel").pack(anchor=tk.W, pady=(12, 0))
        self.next_step = None

    # -------------------------
    # Mostrar inventario como tabla (JSON)
    # -------------------------
    def show_inventory_table(self):
        records = logic.load_inventory_json("inventory_records.json")
        win = tk.Toplevel(self)
        win.title("Inventario - registros (tabla)")
        win.geometry("1000x600")
        # Header
        ttk.Label(win, text="Registros guardados (inventory_records.json)", font=self.font_header).pack(anchor=tk.W, pady=(10, 6), padx=10)

        # Treeview columns
        cols = ("timestamp", "referencia", "producto", "tipo", "rotacion", "ubicacion", "cantidad", "pedido_origen", "pedido_cantidad", "estado")
        tv = ttk.Treeview(win, columns=cols, show="headings")
        # Define headings
        tv.heading("timestamp", text="Timestamp")
        tv.heading("referencia", text="Ref")
        tv.heading("producto", text="Producto")
        tv.heading("tipo", text="Tipo")
        tv.heading("rotacion", text="Rotación")
        tv.heading("ubicacion", text="Ubicación")
        tv.heading("cantidad", text="Cant. (ref)")
        tv.heading("pedido_origen", text="Pedido - Origen")
        tv.heading("pedido_cantidad", text="Pedido - Cant.")
        tv.heading("estado", text="Estado")

        # column widths (adjust)
        tv.column("timestamp", width=180, anchor="w")
        tv.column("referencia", width=90, anchor="w")
        tv.column("producto", width=160, anchor="w")
        tv.column("tipo", width=100, anchor="w")
        tv.column("rotacion", width=80, anchor="w")
        tv.column("ubicacion", width=110, anchor="w")
        tv.column("cantidad", width=80, anchor="center")
        tv.column("pedido_origen", width=110, anchor="w")
        tv.column("pedido_cantidad", width=90, anchor="center")
        tv.column("estado", width=90, anchor="center")

        # scrollbar
        sb = ttk.Scrollbar(win, orient="vertical", command=tv.yview)
        tv.configure(yscroll=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 6))
        tv.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Insert rows
        for rec in records:
            invent = rec.get("inventario_ref", {}) or {}
            cantidad = invent.get("cantidad", "")
            pedido = rec.get("pedido", {}) or {}
            tv.insert("", tk.END, values=(
                rec.get("timestamp", ""),
                rec.get("referencia", ""),
                rec.get("producto", ""),
                rec.get("tipo", ""),
                rec.get("rotacion", ""),
                rec.get("ubicacion", ""),
                cantidad,
                pedido.get("origen", ""),
                pedido.get("cantidad", ""),
                rec.get("final_status", "")
            ))

        # Details panel when selecting a row
        detail_frame = ttk.Frame(win)
        detail_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        detail_label = ttk.Label(detail_frame, text="Seleccione un registro para ver detalles completos", font=self.font_sub)
        detail_label.pack(anchor=tk.W)

        txt = tk.Text(win, height=10, wrap=tk.WORD)
        txt.pack(fill=tk.BOTH, expand=False, padx=10, pady=(0, 10))
        txt.configure(state=tk.DISABLED)

        def on_select(event):
            for sel in tv.selection():
                idx = tv.index(sel)
                rec = records[idx]
                txt.configure(state=tk.NORMAL)
                txt.delete("1.0", tk.END)
                txt.insert(tk.END, json_pretty(rec))
                txt.configure(state=tk.DISABLED)

        tv.bind("<<TreeviewSelect>>", on_select)

        # Buttons
        btns = ttk.Frame(win)
        btns.pack(fill=tk.X, padx=10, pady=(0, 10))
        ttk.Button(btns, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack(side=tk.RIGHT)
        ttk.Button(btns, text="Exportar TXT (append)", command=lambda: export_txt_from_json(records), style="Secondary.TButton").pack(side=tk.RIGHT, padx=(0, 8))

    def _set_next_and_continue(self, step_id: str):
        self.next_step = step_id
        self.on_next()


    def step_recepcion_mercancia(self):
        ttk.Label(self.content, text="Recepción de mercancía", style="CardHeading.TLabel").pack(anchor=tk.W)
        form = ttk.Frame(self.content, style="Content.TFrame", padding=(6, 6))
        form.pack(anchor=tk.W, pady=(8, 0))

        name_var = tk.StringVar(value=self.ctx.product.get("nombre", ""))
        ref_var = tk.StringVar(value=self.ctx.product.get("referencia", ""))
        tipo_var = tk.StringVar(value=self.ctx.product.get("tipo", ""))
        rot_var = tk.StringVar(value=self.ctx.product.get("rotacion", ""))

        ttk.Label(form, text="Nombre:", style="CardText.TLabel").grid(row=0, column=0, sticky="w", pady=6)
        ttk.Entry(form, textvariable=name_var, width=40).grid(row=0, column=1, pady=6, sticky="w")
        ttk.Label(form, text="Referencia:", style="CardText.TLabel").grid(row=1, column=0, sticky="w", pady=6)
        ttk.Entry(form, textvariable=ref_var, width=25).grid(row=1, column=1, pady=6, sticky="w")
        ttk.Label(form, text="Tipo:", style="CardText.TLabel").grid(row=2, column=0, sticky="w", pady=6)
        ttk.Entry(form, textvariable=tipo_var, width=30).grid(row=2, column=1, pady=6, sticky="w")
        ttk.Label(form, text="Rotación:", style="CardText.TLabel").grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(form, textvariable=rot_var, width=20).grid(row=3, column=1, pady=6, sticky="w")

        def save_and_next():
            name = name_var.get().strip()
            ref = ref_var.get().strip()
            tipo = tipo_var.get().strip()
            rot = rot_var.get().strip()
            if not (name and ref and tipo and rot):
                messagebox.showwarning("Validación", "Por favor complete todos los campos de recepción.")
                return
            logic.recepcion_mercancia(self.ctx, name, ref, tipo, rot)
            self.next_step = "verificacion"
            self.on_next()

        ttk.Button(self.content, text="Guardar y continuar", command=save_and_next, style="Primary.TButton").pack(anchor=tk.W, pady=(12, 0))
        self.next_step = None

    def step_verificacion_documental(self):
        ttk.Label(self.content, text="Verificación documental", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Verifique factura, orden de compra y remisión.", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        docs_var = tk.StringVar(value="si")
        rb_frame = ttk.Frame(self.content, style="Content.TFrame")
        rb_frame.pack(anchor=tk.W)
        ttk.Radiobutton(rb_frame, text="Documentos correctos (SÍ)", variable=docs_var, value="si").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(rb_frame, text="Documentos con observaciones (NO)", variable=docs_var, value="no").pack(anchor=tk.W, pady=2)

        def on_confirm():
            ok = docs_var.get() == "si"
            logic.verificacion_documental(self.ctx, ok)
            self.next_step = "decision_conforme"
            self.on_next()

        ttk.Button(self.content, text="Confirmar verificación", command=on_confirm, style="Primary.TButton").pack(anchor=tk.W, pady=12)
        self.next_step = None

    def step_decision_producto_conforme(self):
        ttk.Label(self.content, text="¿Producto conforme?", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Indique si el producto cumple con los requisitos.", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        var = tk.StringVar(value="si")
        ttk.Radiobutton(self.content, text="SÍ - Producto conforme", variable=var, value="si").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(self.content, text="NO - Producto no conforme", variable=var, value="no").pack(anchor=tk.W, pady=2)

        def decide():
            conforme = var.get() == "si"
            logic.decision_producto_conforme(self.ctx, conforme)
            self.next_step = "con_reubicacion" if conforme else "nc_reporte"
            self.on_next()

        ttk.Button(self.content, text="Confirmar decisión", command=decide, style="Primary.TButton").pack(anchor=tk.W, pady=12)
        self.next_step = None

    def step_reporte_no_conformidad(self):
        ttk.Label(self.content, text="Reporte de No Conformidad / Devolución", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Describa el motivo de la no conformidad.", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 8))
        txt = tk.Text(self.content, height=5, wrap=tk.WORD)
        txt.pack(fill=tk.X, pady=(0, 12))

        def save():
            motivo = txt.get("1.0", tk.END).strip()
            if not motivo:
                messagebox.showwarning("Validación", "Describa el motivo de la no conformidad.")
                return
            logic.reporte_no_conformidad_devolucion(self.ctx, motivo)
            self.next_step = "nc_clasificacion"
            self.on_next()

        ttk.Button(self.content, text="Guardar y continuar", command=save, style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_clasificacion(self):
        ttk.Label(self.content, text="Clasificación", style="CardHeading.TLabel").pack(anchor=tk.W)
        p = self.ctx.product
        ttk.Label(self.content, text=f"{p.get('nombre','-')}  |  Ref: {p.get('referencia','-')}  |  Tipo: {p.get('tipo','-')}  |  Rotación: {p.get('rotacion','-')}",
                  style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        logic.clasificacion_tipo_referencia_rotacion(self.ctx)
        ttk.Button(self.content, text="Continuar", command=lambda: self._set_next_and_continue("nc_asignacion"), style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_asignacion_ubicacion(self):
        ttk.Label(self.content, text="Asignación de ubicación", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Indique ubicación en bodega (ej. PAS-01-FILA2):", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 4))
        ubic_var = tk.StringVar(value=self.ctx.location_assigned)
        ttk.Entry(self.content, textvariable=ubic_var, width=30).pack(anchor=tk.W)

        def save():
            u = ubic_var.get().strip()
            if not u:
                messagebox.showwarning("Validación", "Debe asignar una ubicación en bodega.")
                return
            logic.asignacion_ubicacion_bodega(self.ctx, u)
            self.next_step = "nc_registro"
            self.on_next()

        ttk.Button(self.content, text="Asignar y continuar", command=save, style="Primary.TButton").pack(anchor=tk.W, pady=12)
        self.next_step = None

    def step_registro_inventario(self):
        ttk.Label(self.content, text="Registro en inventario", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Ingrese la cantidad a registrar:", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 4))
        qty_var = tk.IntVar(value=self.ctx.inventory.get(self.ctx.product.get("referencia",""), {}).get("cantidad", 0))
        spin = ttk.Spinbox(self.content, from_=0, to=1_000_000, textvariable=qty_var, width=12)
        spin.pack(anchor=tk.W)

        def save():
            q = int(qty_var.get())
            logic.registro_en_sistema_inventario(self.ctx, q)
            self.next_step = "nc_almacenamiento"
            self.on_next()

        ttk.Button(self.content, text="Registrar e ir a almacenamiento", command=save, style="Primary.TButton").pack(anchor=tk.W, pady=12)
        self.next_step = None

    def step_almacenamiento(self):
        ttk.Label(self.content, text="Almacenamiento", style="CardHeading.TLabel").pack(anchor=tk.W)
        ubic = self.ctx.location_assigned or "UBICACIÓN_NO_ASIGNADA"
        ttk.Label(self.content, text=f"Producto almacenado en: {ubic}", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        logic.almacenamiento_estanterias(self.ctx)
        ttk.Button(self.content, text="Continuar a solicitud de pedido", command=lambda: self._set_next_and_continue("nc_solicitud"), style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_solicitud_pedido(self):
        ttk.Label(self.content, text="Solicitud de pedido", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Origen del pedido:", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 4))
        origen_var = tk.StringVar(value=self.ctx.pedido_solicitado.get("origen", "Cliente"))
        origen_cb = ttk.Combobox(self.content, values=["Cliente", "Sede"], textvariable=origen_var, state="readonly", width=18)
        origen_cb.pack(anchor=tk.W, pady=(0, 8))
        ttk.Label(self.content, text="Cantidad solicitada:", style="CardText.TLabel").pack(anchor=tk.W)
        qty_var = tk.IntVar(value=self.ctx.pedido_solicitado.get("cantidad", 1))
        ttk.Spinbox(self.content, from_=1, to=1_000_000, textvariable=qty_var, width=12).pack(anchor=tk.W, pady=(6, 12))

        def save():
            origen = origen_var.get().strip()
            cantidad = int(qty_var.get())
            if not origen or cantidad <= 0:
                messagebox.showwarning("Validación", "Origen y cantidad deben ser válidos.")
                return
            logic.solicitud_pedido(self.ctx, origen, cantidad)
            self.next_step = "nc_disponible"
            self.on_next()

        ttk.Button(self.content, text="Registrar pedido y continuar", command=save, style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_decision_producto_disponible(self):
        ttk.Label(self.content, text="Decisión: ¿Producto disponible?", style="CardHeading.TLabel").pack(anchor=tk.W)
        disponible = logic.decision_producto_disponible(self.ctx)
        ttk.Label(self.content, text=f"Resultado: {'SÍ' if disponible else 'NO'}", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        self.next_step = "entrega_final" if disponible else "nc_despacho"

    def step_despacho(self):
        ttk.Label(self.content, text="Despacho del pedido", style="CardHeading.TLabel").pack(anchor=tk.W)
        logic.despacho_pedido(self.ctx)
        qty = self.ctx.pedido_solicitado.get("cantidad", 0)
        ttk.Label(self.content, text=f"Despachadas {qty} unidades.", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        ttk.Button(self.content, text="Finalizar proceso", command=lambda: self._set_next_and_continue("fin"), style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_reubicacion_sobrestock(self):
        ttk.Label(self.content, text="Reubicación por sobrestock", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="¿Desea reubicar para mitigar riesgo de sobrestock?", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 8))
        var = tk.StringVar(value="no")
        ttk.Radiobutton(self.content, text="SÍ - Reubicar", variable=var, value="si").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(self.content, text="NO - Mantener ubicación", variable=var, value="no").pack(anchor=tk.W, pady=2)
        ubic_var = tk.StringVar(value=self.ctx.location_assigned)
        ttk.Entry(self.content, textvariable=ubic_var, width=30).pack(anchor=tk.W, pady=(8, 12))

        def save():
            nueva = ubic_var.get().strip() if var.get() == "si" else None
            logic.reubicacion_riesgo_sobrestock(self.ctx, nueva)
            self.next_step = "con_pedido_espera"
            self.on_next()

        ttk.Button(self.content, text="Guardar y continuar", command=save, style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_pedido_en_espera(self):
        ttk.Label(self.content, text="Pedido en espera / reclamo", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="¿El pedido queda en espera o hay un reclamo asociado?", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 8))
        var = tk.StringVar(value="no")
        ttk.Radiobutton(self.content, text="Sí - Pedido en espera / reclamo", variable=var, value="si").pack(anchor=tk.W)
        ttk.Radiobutton(self.content, text="No", variable=var, value="no").pack(anchor=tk.W)
        motivo_var = tk.StringVar()
        ttk.Entry(self.content, textvariable=motivo_var, width=60).pack(anchor=tk.W, pady=(8, 12))

        def save():
            motivo = motivo_var.get().strip() if var.get() == "si" else None
            logic.pedido_en_espera_reclamo(self.ctx, motivo)
            self.next_step = "entrega_final"
            self.on_next()

        ttk.Button(self.content, text="Guardar y continuar", command=save, style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_entrega_final(self):
        ttk.Label(self.content, text="Entrega final a cliente", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Confirme si se realizó la entrega final al cliente:", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 8))
        var = tk.StringVar(value="si")
        ttk.Radiobutton(self.content, text="SÍ - Entrega realizada", variable=var, value="si").pack(anchor=tk.W)
        ttk.Radiobutton(self.content, text="NO - Entrega no realizada", variable=var, value="no").pack(anchor=tk.W)

        def save():
            confirm = var.get() == "si"
            logic.entrega_final_a_cliente(self.ctx, confirm)
            self.next_step = "decision_entrega_tiempo"
            self.on_next()

        ttk.Button(self.content, text="Confirmar y continuar", command=save, style="Primary.TButton").pack(anchor=tk.W, pady=12)
        self.next_step = None

    def step_decision_entrega_en_tiempo(self):
        ttk.Label(self.content, text="¿Entrega en tiempo?", style="CardHeading.TLabel").pack(anchor=tk.W)
        var = tk.StringVar(value="si")
        ttk.Radiobutton(self.content, text="SÍ - En tiempo", variable=var, value="si").pack(anchor=tk.W)
        ttk.Radiobutton(self.content, text="NO - Tardía", variable=var, value="no").pack(anchor=tk.W)

        def decide():
            on_time = var.get() == "si"
            logic.decision_entrega_en_tiempo(self.ctx, on_time)
            if not on_time:
                self.next_step = "genera_reclamo"
            else:
                self.next_step = "fin"
            self.on_next()

        ttk.Button(self.content, text="Confirmar", command=decide, style="Primary.TButton").pack(anchor=tk.W, pady=12)
        self.next_step = None

    def step_genera_inconformidad(self):
        ttk.Label(self.content, text="Genera inconformidad / reclamo", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Describa el motivo del reclamo:", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 8))
        txt = tk.Text(self.content, height=5, wrap=tk.WORD)
        txt.pack(fill=tk.X, pady=(0, 12))

        def save():
            detalle = txt.get("1.0", tk.END).strip()
            if not detalle:
                messagebox.showwarning("Validación", "Describa el motivo del reclamo.")
                return
            logic.genera_inconformidad_reclamo(self.ctx, detalle)
            self.next_step = "fin"
            self.on_next()

        ttk.Button(self.content, text="Registrar reclamo y finalizar", command=save, style="Primary.TButton").pack(anchor=tk.W)
        self.next_step = None

    def step_fin(self):
        ttk.Label(self.content, text="FIN", style="CardHeading.TLabel").pack(anchor=tk.W)
        ttk.Label(self.content, text="Proceso finalizado. Guardando registro en archivo JSON...", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 12))
        # call logic.fin and persist record to JSON and also TXT as optional backup
        logic.fin(self.ctx)
        try:
            saved_json = logic.append_record_json(self.ctx, "inventory_records.json")
            # also append to txt as readable backup (optional)
            saved_txt = logic.append_record_txt(self.ctx, "inventory_records.txt")
            ttk.Label(self.content, text=f"Registro JSON guardado en: {saved_json}", style="CardText.TLabel").pack(anchor=tk.W, pady=(6, 2))
            ttk.Label(self.content, text=f"Copia legible guardada en: {saved_txt}", style="CardText.TLabel").pack(anchor=tk.W, pady=(2, 6))
            messagebox.showinfo("Registro guardado", f"Registro agregado a:\n{saved_json}")
        except Exception as e:
            messagebox.showerror("Error al guardar", f"No se pudo guardar el registro: {e}")
        ttk.Button(self.content, text="Ver inventario (tabla)", command=self.show_inventory_table, style="Secondary.TButton").pack(anchor=tk.W, pady=(6, 6))
        ttk.Button(self.content, text="Reiniciar simulación", command=self.reset_context, style="Secondary.TButton").pack(anchor=tk.W)
        self.next_step = None

    # -------------------------
    # Utilities for table view
    # -------------------------
    def show_summary(self):
        win = tk.Toplevel(self)
        win.title("Resumen del flujo ejecutado")
        win.geometry("760x520")
        ttk.Label(win, text="RESUMEN DEL FLUJO EJECUTADO", font=self.font_header).pack(anchor=tk.W, pady=(10, 6), padx=10)
        text = tk.Text(win, wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        text.insert(tk.END, "Historial de actividades:\n\n")
        if self.ctx.history:
            for i, paso in enumerate(self.ctx.history, start=1):
                text.insert(tk.END, f"{i:02d}. {paso}\n")
        else:
            text.insert(tk.END, "No se registraron actividades.\n")
        text.insert(tk.END, "\nEstado final del proceso: " + self.ctx.final_status + "\n\n")
        text.insert(tk.END, "Información del producto:\n")
        if self.ctx.product:
            for k, v in self.ctx.product.items():
                text.insert(tk.END, f" - {k}: {v}\n")
        else:
            text.insert(tk.END, "No hay producto registrado.\n")
        text.insert(tk.END, "\nInventario (registro):\n")
        if self.ctx.inventory:
            for ref, info in self.ctx.inventory.items():
                text.insert(tk.END, f" - {ref}: {info}\n")
        else:
            text.insert(tk.END, "No se registró inventario.\n")
        text.configure(state=tk.DISABLED)
        ttk.Button(win, text="Cerrar", command=win.destroy, style="Secondary.TButton").pack(pady=(6, 10))

    def reset_context(self):
        if messagebox.askyesno("Reiniciar", "¿Desea reiniciar la simulación y limpiar los datos actuales?"):
            self.ctx = ProcessContext()
            logic.inicio(self.ctx)
            self.step_stack = []
            self.current_step_id = None
            self.go_to("inicio")


# -------------------------
# Small helpers
# -------------------------
def json_pretty(obj: Dict[str, Any]) -> str:
    try:
        import json
        return json.dumps(obj, ensure_ascii=False, indent=2)
    except Exception:
        return str(obj)


def export_txt_from_json(records: List[Dict[str, Any]]):
    """
    Exporta todos los registros cargados desde JSON a inventory_records.txt (append).
    Esto es útil para generar una copia legible si se desea.
    """
    try:
        for rec in records:
            # create a small ctx-like dict and write as readable block
            block = [
                "------------------------------------------------------------",
                f"Timestamp: {rec.get('timestamp','')}",
                f"Producto: {rec.get('producto','')}",
                f"Referencia: {rec.get('referencia','')}",
                f"Tipo: {rec.get('tipo','')}",
                f"Rotación: {rec.get('rotacion','')}",
                f"Ubicación: {rec.get('ubicacion','')}",
                f"Inventario ref: {rec.get('inventario_ref',{})}",
                f"Pedido: {rec.get('pedido',{})}",
                f"Estado final: {rec.get('final_status','')}",
                "Historial:",
            ]
            for h in rec.get("history", []):
                block.append(f" - {h}")
            block.append("------------------------------------------------------------")
            block.append("")
            with open("inventory_records.txt", "a", encoding="utf-8") as f:
                f.write("\n".join(block))
        messagebox.showinfo("Exportar TXT", "Exportación completada (append a inventory_records.txt).")
    except Exception as e:
        messagebox.showerror("Error exportando TXT", str(e))