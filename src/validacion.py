"""Funciones de validación de entradas por consola (RF-14)."""


def leer_entero(mensaje, minimo=0):
    """Pide un número entero mayor o igual a minimo hasta recibir un dato válido."""
    while True:
        try:
            valor = int(input(mensaje).strip())
        except ValueError:
            print("Debe escribir un número entero.")
            continue
        if valor < minimo:
            print(f"El número debe ser mayor o igual a {minimo}.")
            continue
        return valor


def leer_texto(mensaje):
    """Pide un texto no vacío (descarta espacios en blanco)."""
    while True:
        texto = input(mensaje).strip()
        if not texto:
            print("Este campo no puede quedar vacío.")
            continue
        return texto


def leer_texto_opcional(mensaje, valor_actual=""):
    """Permite dejar en blanco para conservar valor_actual o ver todos."""
    texto = input(mensaje).strip()
    return texto if texto else valor_actual


def leer_entero_opcional(mensaje, valor_actual, minimo=0):
    """Permite dejar en blanco para conservar valor_actual; si escribe algo, valida entero y mínimo."""
    while True:
        texto = input(mensaje).strip()
        if not texto:
            return valor_actual
        try:
            valor = int(texto)
        except ValueError:
            print("Debe escribir un número entero.")
            continue
        if valor < minimo:
            print(f"El número debe ser mayor o igual a {minimo}.")
            continue
        return valor
