# Catálogo de cenários de teste — Estudante

Use este catálogo para planejar e executar testes. Ele apresenta situações a investigar, não resultados observados. Para cada cenário, consulte os requisitos do sistema e defina o resultado esperado antes de executar.

| ID | Área | Situação a testar |
|---|---|---|
| ENV-01 | Ambiente | Iniciar o servidor e consultar /saude. |
| ENV-02 | Ambiente | Acessar a documentação interativa em /docs. |
| ENV-03 | Ambiente | Executar a carga inicial mais de uma vez e verificar se os registros não são duplicados. |
| EVT-01 | Eventos | Listar todos os eventos cadastrados. |
| EVT-02 | Eventos | Filtrar eventos por status PUBLICADO, RASCUNHO e CANCELADO. |
| EVT-03 | Eventos | Filtrar eventos por categoria. |
| EVT-04 | Eventos | Pesquisar evento por parte do título e da descrição. |
| EVT-05 | Eventos | Consultar um evento existente pelo identificador. |
| EVT-06 | Eventos | Consultar um identificador de evento inexistente. |
| EVT-07 | Eventos | Cadastrar evento com todos os campos válidos. |
| EVT-08 | Eventos | Tentar cadastrar evento sem título. |
| EVT-09 | Eventos | Tentar cadastrar evento com data anterior à data atual. |
| EVT-10 | Eventos | Tentar cadastrar evento com capacidade igual a zero. |
| EVT-11 | Eventos | Cadastrar evento com preço no limite mínimo de R$ 10,00. |
| EVT-12 | Eventos | Cadastrar evento com preço no limite máximo de R$ 500,00. |
| EVT-13 | Eventos | Tentar cadastrar evento com preço de R$ 9,99. |
| EVT-14 | Eventos | Tentar cadastrar evento com preço de R$ 500,01. |
| EVT-15 | Eventos | Atualizar categoria, local ou descrição de um evento. |
| EVT-16 | Eventos | Cancelar evento e verificar seu status após a operação. |
| ATT-01 | Participantes | Cadastrar participante com nome e e-mail válidos. |
| ATT-02 | Participantes | Cadastrar outro participante utilizando e-mail já existente. |
| ATT-03 | Participantes | Informar e-mail em formato inválido. |
| ATT-04 | Participantes | Tentar cadastrar participante sem nome. |
| ATT-05 | Participantes | Pesquisar participante por nome e por e-mail. |
| COU-01 | Cupons | Registrar pedido com cupom percentual ativo e dentro da validade. |
| COU-02 | Cupons | Registrar pedido com cupom de valor fixo. |
| COU-03 | Cupons | Tentar utilizar cupom inativo. |
| COU-04 | Cupons | Tentar utilizar cupom expirado. |
| COU-05 | Cupons | Tentar utilizar cupom cujo limite de usos foi atingido. |
| COU-06 | Cupons | Utilizar cupom fixo cujo valor é superior ao subtotal. |
| COU-07 | Cupons | Informar o código de cupom em letras minúsculas. |
| COU-08 | Cupons | Utilizar repetidamente um cupom com limite de usos e acompanhar o contador. |
| ORD-01 | Pedidos | Registrar pedido válido para evento publicado. |
| ORD-02 | Pedidos | Registrar pedido com quantidade mínima igual a 1. |
| ORD-03 | Pedidos | Registrar pedido com quantidade máxima igual a 8. |
| ORD-04 | Pedidos | Tentar registrar pedido com quantidade igual a zero. |
| ORD-05 | Pedidos | Tentar registrar pedido com quantidade igual a 9. |
| ORD-06 | Pedidos | Tentar registrar pedido para evento em estado RASCUNHO. |
| ORD-07 | Pedidos | Tentar registrar pedido para evento CANCELADO. |
| ORD-08 | Pedidos | Tentar registrar pedido com quantidade superior à capacidade disponível. |
| ORD-09 | Pedidos | Registrar pedido que utilize exatamente todas as vagas restantes. |
| ORD-10 | Pedidos | Conferir subtotal, desconto e total após aplicação de cupom percentual. |
| ORD-11 | Pedidos | Conferir subtotal, desconto e total após aplicação de cupom fixo. |
| ORD-12 | Pedidos | Registrar pedido sem cupom e conferir o cálculo do total. |
| ORD-13 | Pedidos | Tentar registrar pedido com participante inexistente. |
| ORD-14 | Pedidos | Tentar registrar pedido com evento inexistente. |
| ORD-15 | Pedidos | Listar pedidos por status e por evento. |
| ORD-16 | Pedidos | Cancelar pedido confirmado e verificar a disponibilidade de ingressos. |
| ORD-17 | Pedidos | Tentar cancelar novamente um pedido já cancelado. |
| ORD-18 | Pedidos | Tentar cancelar pedido que já possui check-in. |
| CHK-01 | Check-in | Registrar check-in para pedido confirmado ainda não utilizado. |
| CHK-02 | Check-in | Tentar realizar check-in para pedido cancelado. |
| CHK-03 | Check-in | Tentar realizar check-in duas vezes para o mesmo pedido. |
| CHK-04 | Check-in | Tentar realizar check-in para identificador inexistente. |
| RPT-01 | Relatórios | Conferir se a receita considera apenas pedidos confirmados. |
| RPT-02 | Relatórios | Conferir separadamente a quantidade de pedidos confirmados e cancelados. |
| RPT-03 | Relatórios | Conferir o cálculo de ocupação dos eventos publicados. |
| SEC-01 | Permissões | Tentar cadastrar evento com perfil público ou operador. |
| SEC-02 | Permissões | Tentar cadastrar cupom com perfil operador. |
| SEC-03 | Permissões | Tentar registrar pedido com perfil auditor. |
| SEC-04 | Permissões | Consultar relatório com perfil auditor. |
| SEC-05 | Permissões | Acessar rota protegida sem informar perfil autorizado. |
| AUD-01 | Auditoria | Executar cadastro ou cancelamento e verificar o registro correspondente na auditoria. |
| REC-01 | Persistência | Registrar pedido, reiniciar o servidor e verificar se o pedido permanece armazenado. |
| REC-02 | Persistência | Cancelar pedido, reiniciar o servidor e conferir a manutenção do status. |
| REC-03 | Persistência | Conferir se subtotal, desconto e total permanecem consistentes após reinicialização. |

| SEC-06 | Segurança de entrada | Pesquisar eventos utilizando caracteres especiais e uma expressão semelhante a uma tentativa de injeção SQL; verificar que a consulta é tratada como texto. |
| SEC-07 | Segurança de interface | Cadastrar texto com caracteres HTML no título ou descrição e verificar que a interface o apresenta como texto, sem interpretá-lo como marcação. |
| PERF-01 | Desempenho | Medir o tempo de resposta da listagem de eventos em condições normais e registrar quantidade de registros e ambiente. |
| PERF-02 | Desempenho | Executar uma sequência de consultas repetidas e comparar os tempos observados. |
| PERF-03 | Concorrência | Enviar solicitações simultâneas para um evento com poucas vagas e verificar se a capacidade não é ultrapassada. |
| PERF-04 | Concorrência | Enviar solicitações simultâneas utilizando o mesmo cupom limitado e verificar o controle do limite de usos. |
| REC-04 | Recuperação | Com o servidor encerrado, copiar o arquivo SQLite, restaurar a cópia e verificar se os registros essenciais estão disponíveis. |
| REC-05 | Recuperação | Interromper e reiniciar a aplicação durante o ciclo de testes, verificando a disponibilidade e a consistência dos dados após a reinicialização. |
## Registro de execução

Para cada cenário, registre data e hora, testador, versão e ambiente, pré-condições, dados, passos, resultado esperado, resultado observado, status, evidência e identificador do defeito quando houver.

Não marque um caso como aprovado se ele não tiver sido executado. Não registre como resultado observado aquilo que apenas era esperado.
