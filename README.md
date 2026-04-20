# apsilva-srv-data-platform

Unificacao do FED (frontend estatico) com o BED (FastAPI) para execucao local simples, sem Docker.

## O que foi integrado

- Backend FastAPI do BED em app/
- Frontend estatico do FED em frontend/
- FastAPI servindo frontend em /
- Assets frontend servidos em /assets
- API disponivel nas rotas originais (ex.: /health, /databricks/jobs)

## Parametros

Arquivo de parametros:

- .env

Modelo base:

- .env.example

## Executar local

1. Ajuste o arquivo .env com os dados do Databricks.
2. Rode o script:

```bash
./run_local.sh
```

3. Acesse:

- Frontend: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Observacoes

- O historico local usa JSON em `data/history.json`.
- O diretorio `data/` e gerado automaticamente e nao e versionado.
- Para usar Databricks real, preencha DATABRICKS_WORKSPACE e DATABRICKS_TOKEN no .env.
