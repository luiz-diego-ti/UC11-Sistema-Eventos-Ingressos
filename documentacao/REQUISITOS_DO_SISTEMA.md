# Especificação funcional — Sistema de Gestão de Eventos e Ingressos

## 1. Objetivo

O sistema permite cadastrar e consultar eventos, participantes e cupons, registrar pedidos de ingressos, controlar check-in, acompanhar indicadores e consultar registros de auditoria.

As regras deste documento são a referência para o planejamento dos testes. Se o comportamento observado divergir da regra, registre a evidência e descreva a divergência.

## 2. Regras de negócio

| ID | Regra |
|---|---|
| RN01 | O evento deve possuir título, categoria, data, local, capacidade e preço. |
| RN02 | A data do evento deve ser futura no momento do cadastro ou atualização. |
| RN03 | A capacidade deve ser um número inteiro positivo. |
| RN04 | O preço do ingresso deve estar entre 1.000 e 50.000 centavos (R$ 10,00 a R$ 500,00), inclusive. |
| RN05 | O evento pode estar nos estados `RASCUNHO`, `PUBLICADO` ou `CANCELADO`. |
| RN06 | Somente eventos `PUBLICADO` podem receber pedidos. |
| RN07 | O participante deve possuir nome e e-mail em formato válido. |
| RN08 | O e-mail do participante deve ser único. |
| RN09 | A quantidade por pedido deve ser um número inteiro entre 1 e 8, inclusive. |
| RN10 | O pedido não pode ultrapassar a capacidade disponível do evento. |
| RN11 | O identificador do evento e do participante deve existir para registrar um pedido. |
| RN12 | O cupom deve existir, estar ativo, dentro da validade e possuir utilizações disponíveis. |
| RN13 | O cupom percentual aplica o percentual informado ao subtotal. |
| RN14 | O cupom de valor fixo subtrai o valor do desconto do subtotal, sem gerar total negativo. |
| RN15 | A utilização de um cupom deve atualizar seu contador de utilizações. |
| RN16 | O cancelamento de um pedido confirmado e ainda não utilizado deve liberar a capacidade correspondente. |
| RN17 | Um pedido cancelado não pode ser cancelado novamente. |
| RN18 | Pedidos com check-in realizado não podem ser cancelados pelo fluxo comum. |
| RN19 | O check-in só pode ser realizado para pedido confirmado. |
| RN20 | Um pedido não pode receber check-in mais de uma vez. |
| RN21 | Relatórios de receita devem considerar apenas pedidos confirmados. |
| RN22 | Operações relevantes devem gerar registros de auditoria. |
| RN23 | Os dados devem permanecer armazenados após a reinicialização da aplicação. |
| RN24 | Consultas de eventos devem permitir pesquisa por texto, status e categoria. |
| RN25 | Valores informados pelo usuário devem ser tratados como dados, sem execução de conteúdo HTML ou SQL. |
| RN26 | Operações concorrentes não podem ultrapassar a capacidade do evento nem o limite de utilizações de um cupom. |
| RN27 | O procedimento de cópia e restauração da base deve preservar os registros confirmados no momento do backup. |

## 3. Perfis e permissões

| Operação | Público | Operador | Administrador | Auditor |
|---|---:|---:|---:|---:|
| Consultar eventos | Sim | Sim | Sim | Sim |
| Cadastrar/alterar/cancelar evento | Não | Não | Sim | Não |
| Consultar participantes | Não | Sim | Sim | Não |
| Cadastrar participante | Não | Sim | Sim | Não |
| Consultar cupons | Não | Não | Sim | Não |
| Cadastrar cupom | Não | Não | Sim | Não |
| Registrar pedido | Não | Sim | Sim | Não |
| Cancelar pedido | Não | Sim | Sim | Não |
| Registrar check-in | Não | Sim | Sim | Não |
| Consultar pedidos | Não | Sim | Sim | Sim |
| Consultar relatórios | Não | Não | Sim | Sim |
| Consultar auditoria | Não | Não | Sim | Sim |

## 4. Endpoints disponíveis

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/saude` | Verificar disponibilidade. |
| GET | `/api/eventos` | Listar e filtrar eventos. |
| GET | `/api/eventos/{id}` | Consultar evento. |
| POST | `/api/eventos` | Cadastrar evento (administrador). |
| PATCH | `/api/eventos/{id}` | Atualizar evento (administrador). |
| DELETE | `/api/eventos/{id}` | Cancelar evento (administrador). |
| GET | `/api/participantes` | Listar participantes (administrador/operador). |
| POST | `/api/participantes` | Cadastrar participante (administrador/operador). |
| GET | `/api/cupons` | Listar cupons (administrador). |
| POST | `/api/cupons` | Cadastrar cupom (administrador). |
| GET | `/api/pedidos` | Listar pedidos (administrador/operador/auditor). |
| GET | `/api/pedidos/{id}` | Consultar pedido (administrador/operador/auditor). |
| POST | `/api/pedidos` | Registrar pedido (administrador/operador). |
| POST | `/api/pedidos/{id}/cancelar` | Cancelar pedido (administrador/operador). |
| POST | `/api/pedidos/{id}/entrada` | Registrar check-in (administrador/operador). |
| GET | `/api/relatorios/resumo` | Consultar indicadores (administrador/auditor). |
| GET | `/api/auditoria` | Consultar auditoria (administrador/auditor). |

## 5. Critérios para análise

Para cada caso, o estudante deve:
1. Identificar a regra de negócio relacionada.
2. Definir pré-condições e dados.
3. Descrever os passos.
4. Estabelecer o resultado esperado antes de executar.
5. Registrar o resultado observado.
6. Classificar o caso como aprovado, reprovado, bloqueado ou não executado.
7. Anexar evidência e registrar defeito quando houver divergência.
