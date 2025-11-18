#!/usr/bin/env python3
# -*- coding: utf-8 -*-


from typing import Optional, List, Dict, Any
from datetime import datetime
from process_context import ProcessContext
import json
import os
import tempfile


def inicio(ctx: ProcessContext) -> None:
    """Marca el inicio del proceso."""
    ctx.add_history("Inicio del proceso")
    ctx.final_status = "INCOMPLETO"


def recepcion_mercancia(ctx: ProcessContext, nombre: str, referencia: str, tipo: str, rotacion: str) -> None:
    """Registra los datos de recepción en el contexto."""
    ctx.product = {
        "nombre": nombre.strip(),
        "referencia": referencia.strip(),
        "tipo": tipo.strip(),
        "rotacion": rotacion.strip()
    }
    ctx.add_history(f"Recepción de mercancía: {nombre} (ref:{referencia}, tipo:{tipo}, rot:{rotacion})")


def verificacion_documental(ctx: ProcessContext, documentos_ok: bool) -> None:
    """Registra el resultado de la verificación documental."""
    status = "OK" if documentos_ok else "OBSERVACIONES"
    ctx.add_history(f"Verificación documental: {status}")


def decision_producto_conforme(ctx: ProcessContext, conforme: bool) -> None:
    """Registra la decisión sobre conformidad del producto."""
    ctx.add_history(f"Decisión producto conforme: {'SÍ' if conforme else 'NO'}")


def reporte_no_conformidad_devolucion(ctx: ProcessContext, motivo: str) -> None:
    """Registra un reporte de no conformidad / devolución."""
    ctx.report_nonconformity = {"motivo": motivo.strip(), "producto_ref": ctx.product.get("referencia", "")}
    ctx.add_history(f"Reporte no conformidad/devolución: {motivo}")


def clasificacion_tipo_referencia_rotacion(ctx: ProcessContext) -> None:
    """Registra la clasificación por tipo, referencia y rotación en el historial."""
    tipo = ctx.product.get("tipo", "Desconocido")
    ref = ctx.product.get("referencia", "SinRef")
    rot = ctx.product.get("rotacion", "indefinida")
    ctx.add_history(f"Clasificación: tipo={tipo}, ref={ref}, rotación={rot}")


def asignacion_ubicacion_bodega(ctx: ProcessContext, ubicacion: str) -> None:
    """Asigna una ubicación al producto en el contexto."""
    u = ubicacion.strip()
    ctx.location_assigned = u
    ctx.add_history(f"Asignación de ubicación en bodega: {u}")


def registro_en_sistema_inventario(ctx: ProcessContext, cantidad: int) -> None:
    """Registra o actualiza el inventario para la referencia del producto."""
    ref = ctx.product.get("referencia", "SinRef")
    ctx.inventory[ref] = {
        "producto": ctx.product.get("nombre", ""),
        "cantidad": max(0, int(cantidad)),
        "ubicacion": ctx.location_assigned
    }
    ctx.add_history(f"Registro inventario: ref={ref}, cantidad={cantidad}, ubicación={ctx.location_assigned}")


def almacenamiento_estanterias(ctx: ProcessContext) -> None:
    """Registra que el producto fue almacenado en estanterías/zona."""
    ubic = ctx.location_assigned or "UBICACIÓN_NO_ASIGNADA"
    ctx.add_history(f"Almacenamiento en estanterías: {ubic}")


def solicitud_pedido(ctx: ProcessContext, origen: str, cantidad: int) -> None:
    """Registra una solicitud de pedido (cliente o sede)."""
    ctx.pedido_solicitado = {"origen": origen.strip(), "cantidad": int(cantidad)}
    ctx.add_history(f"Solicitud de pedido: origen={origen}, cantidad={cantidad}")


def decision_producto_disponible(ctx: ProcessContext) -> bool:
    """
    Determina si el producto está disponible para despachar.
    Si existe registro en inventario lo calcula; si no, devuelve False.
    """
    ref = ctx.product.get("referencia", "")
    pedido_qty = ctx.pedido_solicitado.get("cantidad", None)
    if ref and pedido_qty is not None and ref in ctx.inventory:
        disponible = ctx.inventory[ref]["cantidad"] >= pedido_qty
        ctx.add_history(f"Decisión producto disponible (automático): {'SÍ' if disponible else 'NO'}")
        return disponible
    ctx.add_history("Decisión producto disponible (automático): NO (sin registro inventario o pedido)")
    return False


def despacho_pedido(ctx: ProcessContext) -> None:
    """Despacha el pedido y actualiza inventario si aplica."""
    ref = ctx.product.get("referencia", "")
    qty = ctx.pedido_solicitado.get("cantidad", 0)
    if ref in ctx.inventory:
        before = ctx.inventory[ref]["cantidad"]
        ctx.inventory[ref]["cantidad"] = max(0, before - qty)
        ctx.add_history(f"Despacho del pedido: cantidad={qty}. Inventario {before} -> {ctx.inventory[ref]['cantidad']}")
    else:
        ctx.add_history(f"Despacho del pedido: cantidad={qty} (sin registro en inventario)")


def reubicacion_riesgo_sobrestock(ctx: ProcessContext, nueva_ubicacion: Optional[str]) -> None:
    """Reubica producto por riesgo de sobrestock si se indica nueva ubicación."""
    if nueva_ubicacion and nueva_ubicacion.strip():
        ctx.location_assigned = nueva_ubicacion.strip()
        ctx.add_history(f"Reubicación por sobrestock: {ctx.location_assigned}")
    else:
        ctx.add_history("Reubicación por sobrestock: NO realizada")


def pedido_en_espera_reclamo(ctx: ProcessContext, motivo: Optional[str]) -> None:
    """Registra pedido en espera o reclamo si se proporciona motivo."""
    if motivo and motivo.strip():
        ctx.add_history(f"Pedido en espera/reclamo: {motivo.strip()}")
    else:
        ctx.add_history("Pedido en espera/reclamo: NO")


def entrega_final_a_cliente(ctx: ProcessContext, realizada: bool) -> None:
    """Registra si la entrega final fue realizada o no."""
    ctx.add_history(f"Entrega final a cliente: {'SÍ' if realizada else 'NO'}")


def decision_entrega_en_tiempo(ctx: ProcessContext, entrega_en_tiempo: bool) -> None:
    """Registra la decisión de entrega en tiempo."""
    ctx.add_history(f"Decisión entrega en tiempo: {'SÍ' if entrega_en_tiempo else 'NO'}")


def genera_inconformidad_reclamo(ctx: ProcessContext, detalle: str) -> None:
    """Registra la generación de una inconformidad / reclamo."""
    ctx.add_history(f"Genera inconformidad/reclamo: {detalle.strip()}")


def fin(ctx: ProcessContext) -> None:
    """Marca el fin del proceso."""
    ctx.add_history("Fin del proceso")
    ctx.final_status = "COMPLETADO"


# -------------------------
# Persistencia JSON / TXT
# -------------------------
def _atomic_write_text(path: str, content: str) -> None:
    """Escribe de forma atómica el contenido en path usando un temporal + replace."""
    dirpath = os.path.dirname(path) or "."
    os.makedirs(dirpath, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=dirpath, prefix=".tmp_", text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except Exception:
            pass
        raise


def append_record_json(ctx: ProcessContext, filepath: str = "inventory_records.json") -> str:
    """
    Agrega un registro JSON al archivo filepath. Si no existe crea un array y agrega el registro.
    Devuelve la ruta absoluta escrita.
    """
    # preparar objeto de registro
    timestamp = datetime.utcnow().isoformat() + "Z"
    ref = ctx.product.get("referencia", "SinRef")
    inventory_entry = ctx.inventory.get(ref, {})
    record: Dict[str, Any] = {
        "timestamp": timestamp,
        "producto": ctx.product.get("nombre", ""),
        "referencia": ctx.product.get("referencia", ""),
        "tipo": ctx.product.get("tipo", ""),
        "rotacion": ctx.product.get("rotacion", ""),
        "ubicacion": ctx.location_assigned,
        "inventario_ref": inventory_entry,
        "pedido": ctx.pedido_solicitado,
        "reporte_no_conformidad": ctx.report_nonconformity,
        "final_status": ctx.final_status,
        "history": ctx.history
    }

    # leer existente
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    data: List[Dict[str, Any]] = []
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
                    if not isinstance(data, list):
                        data = []
        except Exception:
            # si no se puede leer/parsing, reempezamos con lista vacía
            data = []

    data.append(record)

    # escribir de forma atómica
    json_text = json.dumps(data, ensure_ascii=False, indent=2)
    _atomic_write_text(filepath, json_text)

    return os.path.abspath(filepath)


def load_inventory_json(filepath: str = "inventory_records.json") -> List[Dict[str, Any]]:
    """
    Carga y devuelve la lista de registros desde filepath.
    Si no existe, devuelve [].
    """
    if not os.path.exists(filepath):
        return []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except Exception:
        return []


def append_record_txt(ctx: ProcessContext, filepath: str = "inventory_records.txt") -> str:
    """
    Agrega al archivo filepath un bloque con los datos del registro actual (formato legible).
    Devuelve la ruta del archivo escrito.
    """
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    timestamp = datetime.utcnow().isoformat() + "Z"
    ref = ctx.product.get("referencia", "SinRef")
    inventory_entry = ctx.inventory.get(ref, {})
    block = [
        "------------------------------------------------------------",
        f"Timestamp: {timestamp}",
        f"Producto: {ctx.product.get('nombre', '')}",
        f"Referencia: {ctx.product.get('referencia', '')}",
        f"Tipo: {ctx.product.get('tipo', '')}",
        f"Rotación: {ctx.product.get('rotacion', '')}",
        f"Ubicación asignada: {ctx.location_assigned}",
        f"Inventario registrado para ref {ref}: {json.dumps(inventory_entry, ensure_ascii=False)}",
        f"Pedido solicitado: {json.dumps(ctx.pedido_solicitado, ensure_ascii=False)}",
        f"Reporte no conformidad: {json.dumps(ctx.report_nonconformity, ensure_ascii=False)}",
        f"Estado final: {ctx.final_status}",
        "Historial (lista):",
    ]
    for h in ctx.history:
        block.append(f" - {h}")
    block.append("------------------------------------------------------------")
    block.append("")

    # append safely (not atomic, but append mode)
    with open(filepath, "a", encoding="utf-8") as f:
        f.write("\n".join(block))

    return os.path.abspath(filepath)