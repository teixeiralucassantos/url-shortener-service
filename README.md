# URL Shortener Service

Encurtador de URLs com **codificação base62** sobre id autoincremento,
**deduplicação** (a mesma URL longa sempre gera o mesmo código curto),
**TTL opcional** por link e **analytics de clique** — os componentes
reais de um serviço como bit.ly, implementados do zero.

## Funcionalidades

- **Base62** (`base62.py`): codifica/decodifica o id numérico interno
  no código curto (0-9, a-z, A-Z), round-trip verificado.
- **Store** (`store.py`): gera o código a partir do id autoincremento do
  banco, evita duplicar o mesmo link duas vezes, expira links com TTL
  (relógio injetável para testes), registra cada clique para contagem
  posterior.
- **API REST** (`api.py`): encurtar, redirecionar (302) e consultar
  estatísticas de clique.

## Arquitetura

```
src/url_shortener/
├── base62.py      # codificacao do id numerico em codigo curto
├── store.py          # dedupe, TTL, registro de clique (SQLite)
└── api.py                # API REST (FastAPI)
```

## Instalação

```bash
pip install -r requirements.txt
```

## Execução

```bash
uvicorn url_shortener.api:app --app-dir src --reload --port 8009
```

## Exemplo de uso

```bash
curl -X POST http://localhost:8009/shorten -H "Content-Type: application/json" -d '{"long_url": "https://exemplo.com/pagina-muito-longa"}'
curl -i http://localhost:8009/<codigo>
curl http://localhost:8009/<codigo>/stats
```

## Testes

```bash
pytest
```

Os testes cobrem o round-trip de codificação base62, deduplicação (a
mesma URL longa gera sempre o mesmo código), expiração por TTL com
relógio falso controlando o tempo exato, contagem de cliques, e a API
de ponta a ponta incluindo o redirecionamento HTTP real (302 com o
cabeçalho `Location` correto).

## Limitações conhecidas

- Sem rate limiting nem validação de URL maliciosa — fora do escopo
  deste projeto (ver o projeto `rate-limiter-toolkit` para isso).
- Ids sequenciais tornam os códigos previsíveis; um serviço de produção
  real poderia querer ids aleatórios ou particionados.

## Licença

MIT — ver [LICENSE](LICENSE).
