import asyncio
import sys
import os
import re

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.brain import generar_respuesta
from agent.memory import inicializar_db, guardar_mensaje, limpiar_historial

TELEFONO_TEST = "test-auto-001"


def clean(s: str) -> str:
    return s.encode("ascii", errors="replace").decode("ascii")


async def enviar_mensaje(mensaje: str):
    print(f"\nCliente: {mensaje}")
    respuesta = await generar_respuesta(mensaje, [])
    print(f"Agente: {clean(respuesta)}")
    await guardar_mensaje(TELEFONO_TEST, "user", mensaje)
    await guardar_mensaje(TELEFONO_TEST, "assistant", respuesta)


async def main():
    await inicializar_db()
    await limpiar_historial(TELEFONO_TEST)

    print("=" * 55)
    print("   PRUEBA AUTOMATICA - ReparaCell WhatsApp Agent")
    print("=" * 55)

    await enviar_mensaje("Hola, cuanto cuesta cambiar la pantalla de un iPhone?")
    await enviar_mensaje("Tienen garantia?")
    await enviar_mensaje("Donde estan ubicados?")


if __name__ == "__main__":
    asyncio.run(main())
