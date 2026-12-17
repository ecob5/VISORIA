# Desenvolvimento

Siga o README e carregue POSTGRES_PASSWORD no terminal de trabalho.
Execute os comandos abaixo antes de propor mudanças.

```powershell
.venv\Scripts\ruff check .
.venv\Scripts\ruff format --check .
.venv\Scripts\python -m pytest
.venv\Scripts\alembic check
```

Testes de integração usam PostgreSQL com rollback. As sequências de IDs avançam.
Para mudanças de esquema, gere uma revisão com alembic revision --autogenerate,
revise o SQL e teste a migração em banco descartável. Registre decisões em ARCHITECTURE.md.
