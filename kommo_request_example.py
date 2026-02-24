import aiohttp
import asyncio
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from dotenv import load_dotenv


# ============ CONFIGURAÇÕES BÁSICAS ============
# Este arquivo é um MODELO de requisição à API do Kommo.
# Não coloque credenciais reais aqui. Use sempre variáveis de ambiente,
# de preferência centralizadas em um arquivo `.env` para uso local.

# Carrega variáveis do arquivo `.env`, se existir, além das já definidas no ambiente.
load_dotenv()

# Subdomínio do Kommo (ex.: "empresa123")
KOMMO_SUBDOMINIO = os.getenv("KOMMO_SUBDOMINIO", "")

# Token de acesso (Bearer token) do Kommo
KOMMO_TOKEN = os.getenv("KOMMO_TOKEN", "")


def _validar_configuracoes() -> None:
    """
    Garante que o usuário tenha configurado corretamente o subdomínio e o token.

    Em um projeto real, recomenda-se NÃO definir valores padrão e
    forçar o uso de variáveis de ambiente em produção (por exemplo,
    usando um arquivo `.env` apenas para desenvolvimento/local).
    """
    if not KOMMO_SUBDOMINIO or not KOMMO_TOKEN:
        mensagem = (
            "Configurações inválidas para acesso ao Kommo.\n"
            "Defina as variáveis de ambiente 'KOMMO_SUBDOMINIO' e 'KOMMO_TOKEN'.\n"
            "Para uso local, crie um arquivo .env na raiz do projeto contendo, por exemplo:\n"
            "  KOMMO_SUBDOMINIO=seu_subdominio\n"
            "  KOMMO_TOKEN=seu_token_aqui\n"
        )
        raise RuntimeError(mensagem)


HEADERS = {
    "Authorization": f"Bearer {KOMMO_TOKEN}",
    "Content-Type": "application/json",
}


BASE_URL = f"https://{KOMMO_SUBDOMINIO}.kommo.com/api/v4"


def get_date_filter_timestamps() -> Tuple[int, int]:
    """
    Retorna timestamps Unix para filtrar leads entre uma data inicial fixa
    (exemplo) e a data atual. Ajuste as datas conforme sua necessidade.
    """
    data_inicio = datetime(2025, 5, 1, 0, 0, 0)  # Exemplo de data inicial
    data_fim = datetime.now()

    timestamp_inicio = int(data_inicio.timestamp())
    timestamp_fim = int(data_fim.timestamp())

    return timestamp_inicio, timestamp_fim


async def fetch_json(
    session: aiohttp.ClientSession,
    name: str,
    url: str,
    params: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Dict[str, Any]]:
    """
    Faz uma requisição assíncrona à API do Kommo e retorna o JSON consolidado.

    - Faz GET na URL informada
    - Aceita parâmetros de query (params)
    - Suporta paginação automática via campo '_links.next.href'
    """
    all_items: List[Any] = []
    current_url = url
    page = 1
    first_key_global: Optional[str] = None

    while current_url:
        async with session.get(current_url, headers=HEADERS, params=params if page == 1 else None) as response:
            if response.status == 200:
                data = await response.json()
                embedded = data.get("_embedded", {})

                # Extrai os itens principais da resposta
                if embedded:
                    first_key = list(embedded.keys())[0] if embedded else None
                    if first_key_global is None:
                        first_key_global = first_key
                    items = embedded.get(first_key, []) if first_key else []
                else:
                    first_key = list(data.keys())[0] if isinstance(data, dict) and data else None
                    if first_key_global is None:
                        first_key_global = first_key
                    items = data.get(first_key, []) if first_key else []

                if isinstance(items, list):
                    all_items.extend(items)
                    print(f"[{name}] Página {page}: {len(items)} registros encontrados")

                # Verifica se existe próxima página
                links = data.get("_links", {})
                next_link = links.get("next", {}).get("href") if isinstance(links, dict) else None

                if next_link:
                    current_url = next_link
                    params = None  # A URL já contém todos os parâmetros
                    page += 1
                else:
                    current_url = None
            else:
                error_text = await response.text()
                print(f"Erro ao buscar {name}: {response.status}")
                print(f"Detalhes (parcial): {error_text[:200]}")
                return name, {}

    # Monta o dicionário de retorno consolidado
    if all_items:
        key_to_use = first_key_global if first_key_global else "items"
        return name, {key_to_use: all_items}

    return name, {first_key_global: []} if first_key_global else {}


async def exemplo_requisicao_leads() -> None:
    """
    Exemplo de uso do fetch_json para consultar leads do Kommo.

    Este exemplo:
      - configura um filtro de data (created_at)
      - chama o endpoint /leads
      - imprime no console a quantidade total de itens retornados
    """
    _validar_configuracoes()

    timestamp_inicio, timestamp_fim = get_date_filter_timestamps()

    url = f"{BASE_URL}/leads"
    params = {
        "with": "contacts,source,loss_reason,pipelines,custom_fields_values,catalog_elements",
        "filter[created_at][from]": timestamp_inicio,
        "filter[created_at][to]": timestamp_fim,
    }

    async with aiohttp.ClientSession() as session:
        name, data = await fetch_json(session, "leads", url, params=params)

        if not data:
            print("Nenhum dado retornado.")
            return

        first_key = list(data.keys())[0] if isinstance(data, dict) and data else None
        items = data.get(first_key, []) if first_key else []

        print(f"\nResumo da requisição '{name}':")
        print(f"- Itens retornados: {len(items)}")
        print("- Exemplo de campos do primeiro item (se existir):")

        if items:
            primeiro = items[0]
            if isinstance(primeiro, dict):
                for chave in list(primeiro.keys())[:10]:
                    print(f"  {chave}: {primeiro[chave]!r}")
            else:
                print(f"  {type(primeiro).__name__}: {primeiro!r}")
        else:
            print("  Nenhum item na lista.")


async def main() -> None:
    """
    Ponto de entrada assíncrono.

    Em um projeto real, você pode:
      - chamar vários endpoints diferentes
      - orquestrar múltiplas requisições em paralelo
      - integrar essa função em uma aplicação maior (API, ETL, etc.)
    """
    await exemplo_requisicao_leads()


if __name__ == "__main__":
    asyncio.run(main())

