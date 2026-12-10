"""
PAGOS EN MODO DEMOSTRACIÓN (para la expo).

- Tarjeta: se SIMULA una pasarela de pagos. Los datos de la tarjeta se validan
  y se DESCARTAN: nunca se guardan en la base de datos (requisito 3.6 del PDF).
- Transferencia / depósito: se muestran datos bancarios de EJEMPLO.

Cuando el negocio tenga RUC y contrato con una pasarela real (Payphone, Kushki...),
solo hay que reemplazar la función procesar_pago_demo() por la llamada a esa pasarela.
"""
import secrets
from datetime import date

# Tarjetas de prueba (igual que en las pasarelas reales en "modo sandbox")
TARJETA_APROBADA = "4242424242424242"
TARJETA_RECHAZADA = "4000000000000002"

# Datos bancarios SIMULADOS: reemplazar por los reales de la tienda
DATOS_BANCARIOS = {
    "banco": "Banco de ejemplo",
    "tipo": "Cuenta de ahorros",
    "numero": "0000000000",
    "titular": "Train Shop",
    "cedula": "0000000000",
}


def solo_digitos(texto):
    return "".join(c for c in (texto or "") if c.isdigit())


def luhn_valido(numero):
    """Algoritmo de Luhn: el mismo que usan los bancos para detectar números de tarjeta mal escritos."""
    total = 0
    for i, digito in enumerate(reversed(numero)):
        n = int(digito)
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def validar_tarjeta(numero, vencimiento, cvv, titular):
    """Devuelve un diccionario {campo: error}. Vacío = todo correcto."""
    errores = {}
    numero = solo_digitos(numero)
    if not (13 <= len(numero) <= 19) or not luhn_valido(numero):
        errores["numero"] = "Número de tarjeta inválido."

    try:
        mes, anio = vencimiento.split("/")
        mes, anio = int(mes), 2000 + int(anio)
        if not 1 <= mes <= 12:
            raise ValueError
        hoy = date.today()
        if (anio, mes) < (hoy.year, hoy.month):
            errores["vencimiento"] = "La tarjeta está vencida."
    except (ValueError, AttributeError):
        errores["vencimiento"] = "Usa el formato MM/AA."

    if not (3 <= len(solo_digitos(cvv)) <= 4):
        errores["cvv"] = "CVV inválido."
    if len((titular or "").strip()) < 3:
        errores["titular"] = "Escribe el nombre como aparece en la tarjeta."
    return errores


def procesar_pago_demo(numero):
    """Simula la respuesta de la pasarela. Devuelve (aprobado, referencia_o_motivo)."""
    if solo_digitos(numero) == TARJETA_RECHAZADA:
        return False, "Fondos insuficientes (tarjeta de prueba rechazada)."
    return True, "DEMO-" + secrets.token_hex(4).upper()
