#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main.py
Punto de entrada para ejecutar la aplicación GUI.
Ejecute: python main.py
"""

from process_gui import ProcessApp


def main():
    app = ProcessApp()
    app.mainloop()


if __name__ == "__main__":
    main()