# FinTrack

Aplicação web de controle financeiro pessoal desenvolvida com **FastAPI**, **SQLAlchemy** e **SQLite**, com dashboard interativo em **Jinja2**, **Tailwind CSS** e **Chart.js**, filtragem mensal, exportação de relatórios em **CSV** e suíte de testes automatizados com **pytest**.

## Demo ao Vivo
- **Aplicação:** https://fintrack-1cmt.onrender.com/

## Principais Funcionalidades
- **Gestão de transações:** registo de receitas e despesas com validação de dados (`Pydantic`) e remoção de lançamentos.
- **Resumo e dashboard visual:** cálculo automático de receitas, despesas, saldo atual e gráfico de despesas por categoria com **Chart.js**.
- **Filtro por mês:** consulta e visualização filtradas por período (`YYYY-MM`).
- **Exportação CSV:** download de relatório das transações filtradas ou do histórico completo.

## Arquitetura do Projeto
- `app/database.py` — configuração do motor SQLAlchemy e gestão de sessões SQLite.
- `app/models.py` — modelo ORM da entidade `Transaction`.
- `app/schemas.py` — esquemas de entrada, saída e resumo validados com Pydantic.
- `app/services.py` — regras de negócio, agregações, filtros mensais e geração de CSV.
- `app/main.py` — endpoints REST, rotas de página/exportação e health check.
- `app/templates/index.html` — interface web responsiva com dashboard e gráficos.
- `tests/test_api.py` — testes automatizados de fluxo de transações, validação, CSV e exclusão.

## Como Executar Localmente
```bash
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
