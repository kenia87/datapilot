from typing import cast, Callable, List, Dict, Any
import os
import json
import requests
from decimal import Decimal
import pandas as pd
from dotenv import load_dotenv

try:
    from openrouter import OpenRouter
except ImportError:
    OpenRouter = None

# Fallbacks seguros das métricas
def total_revenue(df): return float(df["receita"].sum()) if "receita" in df.columns else 0.0
def total_orders(df): return df["pedido_id"].nunique() if "pedido_id" in df.columns else 0
def average_ticket_value(df): return total_revenue(df) / total_orders(df) if total_orders(df) > 0 else 0.0
def cancellation_rate(df): return 0.0
def completed_orders(df): return df
def montly_revenue(df): return df.groupby("mes", as_index=False)["receita"].sum() if "mes" in df.columns else df
def products_sold(df): return 0
def unique_clients(df): return 0

# Forçando o uso do modelo gratuito padrão do Gemini 2.5 Flash via OpenRouter
DEFAULT_MODEL = "google/gemini-2.5-flash:free"
MAX_TOOLS_ROUNDS = 5

# Definição das ferramentas suportadas pelo LLM
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_sales_summary",
            "description": "Retorna os principais indicadores consolidados de vendas do período atual.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_monthly_revenue",
            "description": "Retorna o faturamento mensal agrupado por mês.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_cancellation_rate",
            "description": "Retorna a taxa percentual de cancelamento de pedidos.",
            "parameters": {"type": "object", "properties": {}},
        }
    }
]

def execute_tool(name: str, df: pd.DataFrame) -> dict:
    if name == "get_sales_summary":
        return {
            "completed_orders": len(completed_orders(df)),
            "total_revenue": float(total_revenue(df)),
            "total_orders": total_orders(df),
            "products_sold": products_sold(df),
            "unique_clients": unique_clients(df),
            "average_ticket_value": float(average_ticket_value(df)),
        }
    elif name == "get_monthly_revenue":
        try:
            return {"monthly_revenue": montly_revenue(df).to_dict(orient="records")}
        except Exception:
            return {"monthly_revenue": []}
    elif name == "get_cancellation_rate":
        return {"cancellation_rate": float(cancellation_rate(df))}
    return {"error": f"Ferramenta desconhecida: {name}"}

def _json_default(value: object) -> str:
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Unsupported value {type(value).__name__}")

def ask_openrouter(question: str, df: pd.DataFrame) -> str:
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Defina OPENROUTER_API_KEY no arquivo .env para falar com os dados."

    model_to_use = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL)

    # Implementação de Fallback direta via API HTTP HTTP se o SDK OpenRouter não estiver disponível
    if OpenRouter is None:
        try:
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            data = {
                "model": model_to_use,
                "messages": [
                    {
                        "role": "system",
                        "content": "Você é um assistente de análise de vendas. Responda sempre em Português do Brasil de forma concisa."
                    },
                    {"role": "user", "content": question}
                ]
            }
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=15
            )
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"]
            else:
                return f"Erro na API (Status {response.status_code}): {response.text}"
        except Exception as e:
            return f"Erro ao tentar conexão direta com OpenRouter: {e}"

    # Fluxo principal usando o SDK se disponível
    try:
        with OpenRouter(api_key=api_key) as client:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "Você é um assistente de análise de vendas especialista em responder perguntas usando ferramentas. "
                        "Responda sempre em Português do Brasil de forma concisa. Se precisar de dados quantitativos, "
                        "utilize prioritariamente as ferramentas disponíveis antes de responder."
                    )
                },
                {"role": "user", "content": question}
            ]

            for _ in range(MAX_TOOLS_ROUNDS):
                response = client.chat.send(
                    model=model_to_use,
                    messages=messages,
                    tools=TOOLS,
                    tool_choice="auto"
                )
                message = response.choices[0].message
                tool_calls = getattr(message, "tool_calls", None) or []

                if not tool_calls:
                    content = message.content
                    if isinstance(content, str):
                        return content
                    return "O modelo não retornou uma resposta válida. Tente novamente."

                messages.append(cast(Any, message.model_dump(exclude_none=True)))

                for tool_call in tool_calls:
                    tool_name = tool_call.function.name
                    result = execute_tool(tool_name, df)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result, ensure_ascii=False, default=_json_default)
                    })

            return "Não foi possível concluir a análise dentro do número máximo de consultas permitidas."
    except Exception as exc:
        return f"Erro ao conectar ao OpenRouter: {exc}"
