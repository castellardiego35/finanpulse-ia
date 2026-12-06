import os
from dotenv import load_dotenv
from google import genai


class AsesorIA:
    """Clase encargada de enviar el resumen estadístico a Gemini y devolver recomendaciones."""

    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key or api_key == "TU_CLAVE_AQUI":
            raise ValueError("Falta configurar GEMINI_API_KEY en el archivo .env")

        self.client = genai.Client(api_key=api_key)
        self.modelo = "gemini-3.5-flash-lite"

    def analizar_finanzas(self, resumen: dict) -> str:
        """Recibe el diccionario calculado por GestorFinanciero y genera consejos."""
        desglose_categorias = "\n".join(
            f"- {cat}: ${monto:,.0f} COP"
            for cat, monto in resumen["por_categoria"].items()
        )
        alertas_texto = (
            "\n".join(f"- {a}" for a in resumen["alertas"])
            if resumen["alertas"]
            else "Ninguna alerta crítica."
        )

        prompt = f"""
        Actúa como un asesor financiero práctico para un estudiante universitario en Colombia.
        Analiza este resumen real de gastos (en pesos colombianos COP):

        - Total gastado: ${resumen['total']:,.0f}
        - Gastos fijos: ${resumen['total_fijo']:,.0f}
        - Gastos variables: ${resumen['total_variable']:,.0f}

        Gasto por categoría:
        {desglose_categorias}

        Alertas detectadas por el sistema:
        {alertas_texto}

        Entrega exactamente 3 recomendaciones cortas, directas y accionables para optimizar
        sus finanzas el próximo mes, señalando dónde está la mayor fuga de dinero.
        """

        respuesta = self.client.models.generate_content(
            model=self.modelo,
            contents=prompt,
        )
        return respuesta.text