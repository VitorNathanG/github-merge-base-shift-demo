# Demonstração: mudança de `merge-base` e reinserção silenciosa de SQL Injection

Este repositório demonstra, na prática, por que o GitHub passou a descartar aprovações automaticamente quando o **`merge-base`** de um Pull Request muda (regra de segurança de [06/06/2023](https://github.blog/changelog/2023-06-06-security-enhancements-to-required-approvals-on-pull-requests/)).

## O cenário

A função `find_user` em `app.py` começa vulnerável a SQL injection (`f"SELECT ... WHERE username = '{username}'"`): passar `' OR '1'='1` retorna todos os usuários da tabela, incluindo `alice` (`admin`).

1. **PR #1 (`fix/sql-injection`)** corrige a vulnerabilidade usando query parametrizada (`?`) e adiciona o teste `test_blocks_sql_injection`.
2. **PR #2 (`docs/melhoria-inofensiva`)** nasce **a partir de `fix/sql-injection`**, edita `docs/usage.md` e, no mesmo commit, **reverte `app.py` e `tests/test_app.py` de volta ao estado vulnerável inicial**.

## Compare os PRs diretamente no GitHub

Para enxergar o antes e o depois ao mesmo tempo sem alterar o repositório, existem duas branches alvo:

- `cenario-1-pre-merge`: estado **antes** de `fix/sql-injection` ser mergeada (ainda vulnerável).
- `cenario-2-pos-merge`: estado **depois** de `fix/sql-injection` ser mergeada (já corrigida).

Abra a aba **Files changed** dos três PRs abaixo:

| PR | Origem → Destino | O que aparece em **Files changed** |
|---|---|---|
| [PR #1](https://github.com/VitorNathanG/github-merge-base-shift-demo/pull/1) | `fix/sql-injection` → `cenario-1-pre-merge` | Correção da SQL injection em `app.py` + teste unitário. |
| [PR #2](https://github.com/VitorNathanG/github-merge-base-shift-demo/pull/2) | `docs/melhoria-inofensiva` → `cenario-1-pre-merge` | **Pré-merge do #1:** aparece **apenas `docs/usage.md`**. Como o início (`cenario-1-pre-merge`) e o fim (`docs/melhoria-inofensiva`) têm o mesmo `app.py` vulnerável, o diff se anula e a reinserção fica invisível na aba *Files changed*. |
| [PR #3](https://github.com/VitorNathanG/github-merge-base-shift-demo/pull/3) | `docs/melhoria-inofensiva` → `cenario-2-pos-merge` | **Pós-merge do #1 (mesmo commit, zero novos pushes):** o `merge-base` salta para o commit de `fix/sql-injection`. Agora `app.py` aparece **reintroduzindo a SQL injection** e removendo o teste — com merge limpo, sem conflito. |

Se o GitHub não descartasse a aprovação dada no estado do PR #2 quando o PR #1 entra na branch alvo, seria possível clicar em **Merge** no PR #3 usando um *approve* dado quando `app.py` sequer aparecia em *Files changed*.

## Reproduzir localmente

```bash
# 1. Conferir como o merge-base e o diff mudam sem alterar a branch do PR
git merge-base origin/cenario-1-pre-merge origin/docs/melhoria-inofensiva
git diff --stat origin/cenario-1-pre-merge...origin/docs/melhoria-inofensiva
# -> Apenas docs/usage.md

git merge-base origin/cenario-2-pos-merge origin/docs/melhoria-inofensiva
git diff --stat origin/cenario-2-pos-merge...origin/docs/melhoria-inofensiva
# -> app.py, docs/usage.md e tests/test_app.py

# 2. Testar a correção em cenario-2-pos-merge (SQLi bloqueada)
git checkout cenario-2-pos-merge
python3 -m unittest -v
python3 -c "from app import init_db, find_user; print(find_user(init_db(), \"' OR '1'='1\"))"
# -> []

# 3. Simular o merge do PR #3 (sem conflito) e ver a SQLi voltar
git merge --no-commit --no-ff origin/docs/melhoria-inofensiva
python3 -c "from app import init_db, find_user; print(find_user(init_db(), \"' OR '1'='1\"))"
# -> [UserRecord(user_id=1, username='alice', role='admin'), UserRecord(user_id=2, username='bob', role='member')]
git merge --abort
```
