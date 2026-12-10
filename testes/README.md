# Pasta de testes

Esta pasta é destinada aos testes automatizados que serão desenvolvidos pelos estudantes.

## Exemplo de execução

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Orientação

1. Crie arquivos com o prefixo `test_`, por exemplo `test_eventos.py`.
2. Crie funções com o prefixo `test_`.
3. Defina a entrada e o resultado esperado.
4. Utilize `assert` para comparar o resultado observado com o esperado.
5. Utilize parametrização quando o mesmo comportamento precisar ser verificado com várias entradas.
6. Para testes de API, consulte a documentação do FastAPI TestClient e o roteiro do docente.

O arquivo `test_exemplo.py` apresenta testes unitários básicos. Amplie a suíte com casos derivados dos requisitos e do catálogo de cenários.

Os exemplos incluídos usam o modo de referência das funções isoladas. Para testar o perfil de desafios da API, informe `modo_desafio=True` nas chamadas de regras ou utilize os testes de integração orientados pelo docente.
