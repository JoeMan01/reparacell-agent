import os
import yaml
import logging
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("agentkit")

AI_PROVIDER = os.getenv("AI_PROVIDER", "deepseek")

if AI_PROVIDER == "deepseek":
    client = AsyncOpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
    )
    MODEL = "deepseek-chat"
else:
    client = AsyncOpenAI(
        api_key=os.getenv("ANTHROPIC_API_KEY"),
    )
    MODEL = "gpt-4o"


def cargar_config_prompts() -> dict:
    try:
        with open("config/prompts.yaml", "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        logger.error("config/prompts.yaml no encontrado")
        return {}


def cargar_system_prompt() -> str:
    config = cargar_config_prompts()
    return config.get("system_prompt", "Eres un asistente util. Responde en espanol.")


def obtener_mensaje_error() -> str:
    config = cargar_config_prompts()
    return config.get("error_message", "Lo siento, estoy teniendo problemas tecnicos.")


def obtener_mensaje_fallback() -> str:
    config = cargar_config_prompts()
    return config.get("fallback_message", "Disculpa, no entendi tu mensaje. Podrias reformularlo?")


async def generar_respuesta(mensaje: str, historial: list[dict]) -> str:
    if not mensaje or len(mensaje.strip()) < 2:
        return obtener_mensaje_fallback()

    system_prompt = cargar_system_prompt()

    mensajes = [{"role": "system", "content": system_prompt}]
    for msg in historial:
        mensajes.append({
            "role": msg["role"],
            "content": msg["content"]
        })
    mensajes.append({"role": "user", "content": mensaje})

    try:
        response = await client.chat.completions.create(
            model=MODEL,
            max_tokens=1024,
            messages=mensajes,
        )

        respuesta = response.choices[0].message.content
        tokens_in = response.usage.prompt_tokens
        tokens_out = response.usage.completion_tokens
        logger.info(f"Respuesta generada ({tokens_in} in / {tokens_out} out)")
        return respuesta

    except Exception as e:
        logger.error(f"Error API: {e}")
        return obtener_mensaje_error()
