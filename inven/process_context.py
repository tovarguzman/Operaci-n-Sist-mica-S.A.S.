#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
process_context.py
Contiene la definición del contexto del proceso (ProcessContext).
Este módulo es pequeño y reutilizable por la lógica y la GUI.
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class ProcessContext:
    """
    Contexto que mantiene los datos del producto, inventario y el historial.
    - product: metadatos del producto (nombre, referencia, tipo, rotación)
    - inventory: diccionario indexado por referencia con cantidad y ubicación
    - history: lista de eventos para el resumen / auditoría
    - report_nonconformity: datos del reporte si aplica
    - location_assigned: ubicación actualmente asignada al producto
    - pedido_solicitado: diccionario con origen/cantidad cuando el pedido es creado
    - final_status: estado final del proceso ("INCOMPLETO" / "COMPLETADO")
    """
    product: Dict[str, str] = field(default_factory=dict)
    inventory: Dict[str, Dict] = field(default_factory=dict)
    history: List[str] = field(default_factory=list)
    report_nonconformity: Dict[str, str] = field(default_factory=dict)
    location_assigned: str = ""
    pedido_solicitado: Dict[str, int] = field(default_factory=dict)
    final_status: str = "INCOMPLETO"

    def add_history(self, text: str):
        """Añade una entrada al historial con texto claro."""
        self.history.append(text)