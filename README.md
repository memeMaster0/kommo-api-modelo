# Template de Requisição à API do Kommo

Este diretório contém um **modelo simples em Python** para realizar requisições assíncronas à API v4 do Kommo, com suporte a:

- Configuração via **variáveis de ambiente** (sem credenciais hardcoded)
- Requisição **assíncrona** usando `aiohttp`
- Tratamento básico de **paginação** via `_links.next.href`
- Exemplo de consulta ao endpoint `/leads` com filtro de data

> Importante: este projeto é apenas um **modelo de requisição**. Não contém a lógica de relatórios, tratamento de dados em Excel ou regras de negócio do script original.

---

## Estrutura

- `kommo_request_example.py` – Script de exemplo com:
  - funções de configuração
  - função genérica `fetch_json` para chamadas à API
  - exemplo de uso consultando leads
- `requirements.txt` – Dependências mínimas do projeto
- `.gitignore` – Itens padrão para projetos Python (inclui `.env`)
- `.env.exemple` – Exemplo de arquivo `.env` **sem credenciais reais**

---

## Pré-requisitos

- Python **3.9+** (recomendado)
- Pip atualizado

---

## Instalação

1. Crie e ative um ambiente virtual (opcional, mas recomendado):

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# ou
source .venv/bin/activate  # Linux / macOS
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

---

## Configuração das credenciais

O script **não** contém credenciais hardcoded. Ele lê o subdomínio e o token a partir de variáveis de ambiente, podendo usar:

- variáveis de ambiente do sistema (Windows, Linux, macOS), ou
- um arquivo `.env` na raiz do projeto (carregado automaticamente via `python-dotenv`).

Defina as variáveis de ambiente antes de executar o script:

- `KOMMO_SUBDOMINIO` – Subdomínio da sua conta Kommo (ex.: `empresa123`)
- `KOMMO_TOKEN` – Bearer token de acesso à API do Kommo

### Exemplo usando arquivo `.env` (desenvolvimento/local)

1. Copie o arquivo `.env.exemple` para `.env`:

```bash
cp .env.exemple .env  # Linux / macOS
# ou faça a cópia manualmente no Windows
```

2. Edite o arquivo `.env` preenchendo seus valores reais:

```bash
KOMMO_SUBDOMINIO=seu_subdominio_aqui
KOMMO_TOKEN=seu_token_aqui
```

> Importante: o arquivo `.env` está listado no `.gitignore` e **não deve ser versionado**.

### Exemplo no Windows (PowerShell)

```powershell
$env:KOMMO_SUBDOMINIO="seu_subdominio_aqui"
$env:KOMMO_TOKEN="seu_token_aqui"
```

### Exemplo no Linux / macOS

```bash
export KOMMO_SUBDOMINIO="seu_subdominio_aqui"
export KOMMO_TOKEN="seu_token_aqui"
```

---

## Como executar o exemplo

No diretório `kommo-api-request-template`, execute:

```bash
python kommo_request_example.py
```

O script irá:

- validar se o subdomínio e o token foram configurados
- montar um filtro de data de exemplo
- chamar o endpoint `/leads`
- exibir no console:
  - quantidade total de registros retornados
  - alguns campos do primeiro registro (se existir)

---

## Uso como base para outros projetos

Você pode usar `kommo_request_example.py` como **modelo** para:

- criar ETLs que leem dados do Kommo
- integrar a API em uma aplicação web ou backend
- montar scripts de sincronização de dados

Sugestões:

- extraia a função `fetch_json` para um módulo reutilizável
- crie funções específicas para cada endpoint que você utiliza
- trate erros e logs de forma mais robusta em produção

