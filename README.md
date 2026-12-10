# Sistema de Gestão de Eventos e Ingressos — UC 11

O sistema foi preparado para diferentes atividades da UC 11: testes funcionais, análise de valores-limite, testes de API, testes unitários, integração, gestão de defeitos, regressão, segurança, relatórios e implantação.

## Versão 1.1.0 — código em português

Use uma nova pasta e gere uma base nova; a base e as requisições da versão 1.0.0 não são compatíveis.

## 1. Requisitos para execução

- Windows 10 ou 11.
- Python 3.11 ou 3.12 instalado.
- Acesso à internet durante a instalação das dependências.
- Navegador atualizado (Chrome ou Edge).
- VS Code é recomendado, mas não obrigatório.

## 2. Instalação no Windows (PowerShell)

1. Extraia o ZIP em uma pasta local.
2. Abra o PowerShell dentro da pasta `Sistema_QA_Eventos_Ingressos_UC11`.
3. Crie o ambiente virtual:

```powershell
py -3.12 -m venv .venv
```

Se `py -3.12` não estiver disponível, use `python -m venv .venv`.

4. Instale as dependências:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

5. Crie a base de dados e os registros fictícios:

```powershell
.\.venv\Scripts\python.exe -m aplicativo.carga_inicial
```

6. Inicie a aplicação:

```powershell
.\.venv\Scripts\python.exe -m uvicorn aplicativo.principal:aplicativo --reload
```

7. Abra no navegador:

- Aplicação: http://127.0.0.1:8000
- Documentação interativa da API (Swagger): http://127.0.0.1:8000/docs
- Documentação alternativa (ReDoc): http://127.0.0.1:8000/redoc
- Verificação de disponibilidade: http://127.0.0.1:8000/saude

Para encerrar o servidor, pressione `Ctrl+C` no terminal.

## 3. Perfis de teste

A interface permite selecionar um perfil. A API utiliza os cabeçalhos `X-Perfil` e `X-Usuario` para simular permissões no ambiente didático.

| Perfil | Operações principais |
|---|---|
| `administrador` | Gerenciar eventos, participantes, cupons, pedidos, relatórios e auditoria. |
| `operador` | Consultar participantes e registrar pedidos, cancelamentos e check-ins. |
| `auditor` | Consultar pedidos, relatórios e auditoria. |

Na documentação Swagger, informe os cabeçalhos quando a rota exigir:
- `X-Perfil`: `administrador`, `operador` ou `auditor`.
- `X-Usuario`: identificação fictícia do estudante.

A autenticação por cabeçalho é uma simulação pedagógica de autorização. Não representa um mecanismo de autenticação adequado para produção.

## 4. Dados de treinamento

A carga inicial contém 6 eventos em diferentes situações, 7 participantes fictícios, 6 cupons em condições diferentes, pedidos confirmados e cancelados, um pedido com check-in já registrado e registros iniciais de auditoria.

Todos os nomes e endereços de e-mail usam dados fictícios. Não substitua por dados reais de clientes.

## 5. Reinicialização da base

1. Encerre o servidor com `Ctrl+C`.
2. Exclua o arquivo `dados/uc11_qa.db`.
3. Execute novamente:

```powershell
.\.venv\Scripts\python.exe -m aplicativo.carga_inicial
```

4. Inicie o servidor.

O comando de carga inicial não duplica os dados quando a base já contém eventos.

## 6. Estrutura do projeto

```text
Sistema_QA_Eventos_Ingressos_UC11_PT/
├── aplicativo/
│   ├── configuracao.py
│   ├── banco.py
│   ├── principal.py
│   ├── regras.py
│   ├── modelos.py
│   ├── carga_inicial.py
│   └── estaticos/
│       ├── index.html
│       ├── estilos.css
│       └── interface.js
├── dados/
├── documentacao/
│   ├── CATALOGO_DE_CENARIOS_DE_TESTE.md
│   ├── PLANO_E_REGISTRO_DE_TESTES.md
│   └── REQUISITOS_DO_SISTEMA.md
├── testes/
│   ├── README.md
│   └── test_exemplo.py
└── requirements.txt
```

## 7. Como utilizar nas atividades

- Testes funcionais: utilize a interface e a documentação Swagger.
- Testes de API: utilize Swagger, Postman ou Hoppscotch.
- Testes unitários: examine `aplicativo/regras.py` e crie testes em `testes/`.
- Testes de integração: observe as operações que relacionam eventos, participantes, cupons, pedidos e capacidade.
- Testes de regressão: repita os casos após uma correção.
- Gestão de defeitos: utilize o modelo de registro disponibilizado em `documentacao/PLANO_E_REGISTRO_DE_TESTES.md`.

## 8. Configuração e testes automatizados

O PowerShell permite selecionar o perfil antes de iniciar o servidor:

```powershell
$env:UC11_MODO_DESAFIO = "1"
```

Para usar outra base, informe `$env:UC11_CAMINHO_BANCO = "dados/testes.db"` antes da carga e da inicialização. Use bases separadas para cada perfil. O arquivo `.env.example` é apenas uma referência; não é carregado automaticamente.

Execute os exemplos unitários:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Os exemplos utilizam o modo de referência das funções isoladas. Consulte `testes/README.md` para ampliar os testes.

## 9. Observações

Este é um ambiente local de treinamento. Não o publique na internet, não utilize dados reais e não utilize os perfis simulados como autenticação de produção. O sistema contém um perfil de desafios para fins didáticos; siga a orientação do docente e não altere a configuração inicial sem autorização.
