"""
Servicio de IA con Groq (LLaMA 3 70B).
Centraliza todas las llamadas al modelo de lenguaje.
"""

import requests
from config import AppConfig


class GroqService:
    """Servicio de IA. Todas las prompts se construyen aquí."""

    def __init__(self) -> None:
        self._api_key = AppConfig.GROQ_API_KEY
        self._base_url = AppConfig.GROQ_BASE_URL
        self._model = "llama-3.1-8b-instant"
        self._has_key = bool(self._api_key)

    def _call(self, messages: list, max_tokens: int = 150, temperature: float = 0.7) -> str:
        """Llamada base al API de Groq."""
        if not self._has_key:
            return "Error: Configura GROQ_API_KEY"
        try:
            url = self._base_url + "/chat/completions"
            headers = {
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self._model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature
            }
            response = requests.post(url, headers=headers, json=payload, timeout=12)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except requests.exceptions.HTTPError as e:
            return f"Error de conexión: {e}"
        except Exception as e:
            return f"Error: {str(e)[:50]}"

    def ask(self, prompt: str, system: str = None, max_tokens: int = 200) -> str:
        """Pregunta libre al asistente."""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        try:
            return self._call(messages, max_tokens=max_tokens)
        except Exception as e:
            return f"Error de conexión: {str(e)[:60]}"

    def get_time_greeting(self, hour: int, timezone: str) -> str:
        """Saludo creativo según la hora del día."""
        if hour < 12:
            period = "mañana"
        elif hour < 18:
            period = "tarde"
        else:
            period = "noche"
        prompt = (
            f"Genera un saludo creativo en español para alguien que revisa el reloj "
            f"en la {period} (hora {hour}:00 en {timezone}). "
            f"Sé poético, breve y original. Máximo 20 palabras."
        )
        return self.ask(prompt, max_tokens=60)

    def explain_cronolink(self, hand_type: str, value: int, total: int) -> str:
        """Explica la CronoLink educativamente."""
        names = {"hour": "horas", "minute": "minutos", "second": "segundos"}
        name = names.get(hand_type, hand_type)
        prompt = (
            f"Explica brevemente en español cómo una Lista Circular Doblemente Enlazada "
            f"modela la manecilla de {name} del reloj. "
            f"Nodo actual: {value} de {total} nodos. Tono educativo, máximo 25 palabras."
        )
        return self.ask(prompt, max_tokens=80)

    def suggest_alarm_label(self, hour: int, minute: int) -> str:
        """Sugiere un nombre creativo para una alarma."""
        hour_12 = hour % 12 or 12
        period = "AM" if hour < 12 else "PM"
        prompt = (
            f"Sugiere un nombre corto y creativo en español para una alarma a las "
            f"{hour_12}:{minute:02d} {period}. "
            f"Sé divertido. Máximo 4 palabras, sin comillas."
        )
        return self.ask(prompt, max_tokens=20)

    def analyze_day(self, alarms: list) -> str:
        """Analiza el día del usuario según sus alarmas."""
        if not alarms:
            return "No tienes alarmas configuradas. ¡Es un día libre!"
        alarm_times = []
        for a in alarms:
            if a.get("active"):
                alarm_times.append(f"{a['hour']:02d}:{a['minute']:02d} ({a['label']})")
        if not alarm_times:
            return "Todas tus alarmas están desactivadas. ¿Descansando hoy?"
        times_str = ", ".join(alarm_times)
        prompt = (
            f"Analiza el día de un estudiante con estas alarmas activas: {times_str}. "
            f"Da 2 consejos de productividad breves y motivadores en español. "
            f"Máximo 40 palabras."
        )
        return self.ask(prompt, max_tokens=120)

    def fun_time_fact(self, hour: int, minute: int) -> str:
        """Genera un dato curioso sobre la hora actual."""
        prompt = (
            f"Da un dato curioso, histórico o científico interesante sobre las {hour}:{minute:02d} "
            f"o sobre el número {hour} o {minute} en el contexto del tiempo. "
            f"Responde en español, máximo 30 palabras, sin prefijos como 'Dato:'."
        )
        return self.ask(prompt, max_tokens=80)

    def chat(self, history: list, user_msg: str) -> str:
        """Chat con historial de conversación."""
        from datetime import datetime
        now   = datetime.now()
        h12   = now.strftime("%I").lstrip("0") or "12"
        mins  = now.strftime("%M")
        ampm  = "AM" if now.hour < 12 else "PM"
        fecha = now.strftime("%A %d de %B de %Y")
        system = (
            f"Eres el asistente del Reloj Analógico CronoLink, una app educativa "
            f"de la Universidad Cooperativa de Colombia. "
            f"La hora actual es {h12}:{mins} {ampm} del {fecha}. "
            f"Puedes responder sobre el tiempo, las estructuras de datos (Listas Circulares "
            f"Doblemente Enlazadas), productividad y el reloj. "
            f"Responde siempre en español, de forma concisa (máximo 50 palabras). "
            f"Sé amigable y usa emojis ocasionalmente."
        )
        messages = [{"role": "system", "content": system}]
        for entry in history[-8:]:
            messages.append({"role": entry["role"], "content": entry["content"]})
        messages.append({"role": "user", "content": user_msg})
        try:
            return self._call(messages, max_tokens=150)
        except Exception as e:
            return f"Error: {str(e)[:60]}"
