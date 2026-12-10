/* Interface do sistema de eventos e ingressos.
   As funções abaixo consultam a API e atualizam o HTML sem recarregar a página.
*/

// Localiza um elemento da página pelo identificador definido no HTML.
const elemento = (id) => document.getElementById(id);

// Os valores monetários chegam em centavos; converte-os para reais na apresentação.
const formatarMoeda = (centavos) => (Number(centavos || 0) / 100)
    .toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
const perfilAtual = () => elemento("perfil").value;
const usuarioAtual = () => elemento("usuario").value.trim() || "aluno";

/** Centraliza as chamadas HTTP e o tratamento das respostas da API. */
async function chamarApi(caminho, opcoes = {}) {
    // Cabeçalhos simulam perfis de acesso; não são autenticação real.
    const cabecalhos = {
        "Content-Type": "application/json",
        "X-Perfil": perfilAtual(),
        "X-Usuario": usuarioAtual(),
        ...(opcoes.headers || {})
    };
    const resposta = await fetch(caminho, { ...opcoes, headers: cabecalhos });
    const texto = await resposta.text();
    let dados = null;
    // Algumas respostas podem não conter JSON. Nesse caso, mantém o texto original.
    try {
        dados = texto ? JSON.parse(texto) : null;
    } catch {
        dados = texto;
    }
    // fetch não lança automaticamente erros HTTP 4xx/5xx: verifica resposta.ok.
    if (!resposta.ok) {
        const detalhe = dados && dados.detail
            ? (typeof dados.detail === "string" ? dados.detail : JSON.stringify(dados.detail))
            : resposta.statusText;
        throw new Error(`${resposta.status} – ${detalhe}`);
    }
    return dados;
}

/** Apresenta o retorno da operação na área de avisos. */
function notificar(mensagem, erro = false) {
    const caixa = elemento("aviso");
    caixa.textContent = mensagem;
    caixa.className = `aviso visivel ${erro ? "erro" : "sucesso"}`;
}

/** Alterna a seção visível e o estado visual do botão de navegação. */
function mostrarAba(id) {
    document.querySelectorAll(".painel").forEach(painel =>
        painel.classList.toggle("ativo", painel.id === id));
    document.querySelectorAll(".navegacao button").forEach(botao =>
        botao.classList.toggle("ativo", botao.dataset.aba === id));
}
// Associa cada botão ao módulo definido em seu atributo data-aba.
document.querySelectorAll(".navegacao button").forEach(botao =>
    botao.addEventListener("click", () => mostrarAba(botao.dataset.aba)));

/** Converte caracteres especiais para texto seguro antes de montar marcação HTML. */
function escaparHtml(valor) {
    const texto = String(valor ?? "");
    return texto.replace(/[&<>"']/g, caractere => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[caractere]));
}
// A função de célula utiliza o escape para não interpretar dados como marcação.
function celula(valor) {
    return `<td>${escaparHtml(valor)}</td>`;
}

/** Consulta eventos e preenche a tabela com os registros retornados. */
async function carregarEventos() {
    // Acrescenta somente os filtros preenchidos à URL da requisição GET.
    const parametros = new URLSearchParams();
    if (elemento("pesquisaEvento").value)
        parametros.set("pesquisa", elemento("pesquisaEvento").value);
    if (elemento("situacaoEvento").value)
        parametros.set("situacao", elemento("situacaoEvento").value);
    if (elemento("categoriaEvento").value)
        parametros.set("categoria", elemento("categoriaEvento").value);
    const dados = await chamarApi(`/api/eventos?${parametros}`);
    // map transforma cada objeto JSON em uma linha; join reúne as linhas da tabela.
    elemento("linhasEventos").innerHTML = dados.map(evento => `<tr>
        ${celula(evento.id)}${celula(evento.titulo)}${celula(evento.data_evento)}
        ${celula(evento.situacao)}${celula(evento.capacidade)}${celula(evento.vendidos)}
        ${celula(evento.disponiveis)}${celula(formatarMoeda(evento.preco_unitario_centavos))}
    </tr>`).join("");
}

/** Pesquisa participantes pelo nome ou e-mail. */
async function carregarParticipantes() {
    const pesquisa = encodeURIComponent(elemento("pesquisaParticipante").value || "");
    const dados = await chamarApi(`/api/participantes${pesquisa ? `?pesquisa=${pesquisa}` : ""}`);
    elemento("linhasParticipantes").innerHTML = dados.map(participante => `<tr>
        ${celula(participante.id)}${celula(participante.nome)}
        ${celula(participante.email)}${celula(participante.telefone)}
    </tr>`).join("");
}

/** Exibe os cupons; apresenta percentuais e valores monetários conforme o tipo. */
async function carregarCupons() {
    const dados = await chamarApi("/api/cupons");
    elemento("linhasCupons").innerHTML = dados.map(cupom => `<tr>
        ${celula(cupom.codigo)}${celula(cupom.tipo_desconto)}
        ${celula(cupom.tipo_desconto === "PERCENTUAL" ? `${cupom.valor}%` : formatarMoeda(cupom.valor))}
        ${celula(`${cupom.usos_realizados}/${cupom.maximo_usos}`)}
        ${celula(cupom.validade)}${celula(cupom.ativo ? "Sim" : "Não")}
    </tr>`).join("");
}

/** Consulta pedidos usando filtros opcionais de situação e evento. */
async function carregarPedidos() {
    const parametros = new URLSearchParams();
    if (elemento("situacaoPedido").value)
        parametros.set("situacao", elemento("situacaoPedido").value);
    if (elemento("idEventoPedido").value)
        parametros.set("id_evento", elemento("idEventoPedido").value);
    const dados = await chamarApi(`/api/pedidos?${parametros}`);
    elemento("linhasPedidos").innerHTML = dados.map(pedido => `<tr>
        ${celula(pedido.id)}${celula(pedido.titulo_evento)}${celula(pedido.nome_participante)}
        ${celula(pedido.quantidade)}${celula(formatarMoeda(pedido.total_centavos))}
        ${celula(pedido.situacao)}${celula(pedido.entrada_realizada ? "Sim" : "Não")}
    </tr>`).join("");
}

/** Consulta os indicadores e mostra também o JSON para facilitar a conferência. */
async function carregarRelatorio() {
    const dados = await chamarApi("/api/relatorios/resumo");
    const indicadores = [
        ["Eventos", dados.total_eventos],
        ["Pedidos confirmados", dados.pedidos_confirmados],
        ["Pedidos cancelados", dados.pedidos_cancelados],
        ["Receita", formatarMoeda(dados.receita_centavos)],
        ["Ingressos vendidos", dados.ingressos_vendidos],
        ["Ocupação", `${dados.percentual_ocupacao}%`]
    ];
    elemento("cartoesRelatorio").innerHTML = indicadores.map(([rotulo, valor]) =>
        `<div class="indicador"><span>${escaparHtml(rotulo)}</span><strong>${escaparHtml(valor)}</strong></div>`
    ).join("");
    // textContent mostra o JSON como texto, sem interpretá-lo como código HTML.
    elemento("jsonRelatorio").textContent = JSON.stringify(dados, null, 2);
}

/** Mostra o histórico das operações registradas pelo servidor. */
async function carregarAuditoria() {
    const dados = await chamarApi("/api/auditoria");
    elemento("linhasAuditoria").innerHTML = dados.map(registro => `<tr>
        ${celula(registro.criado_em)}${celula(registro.responsavel)}${celula(registro.perfil)}
        ${celula(registro.acao)}${celula(registro.entidade)}${celula(registro.id_entidade)}
        ${celula(registro.detalhes)}
    </tr>`).join("");
}

/** Converte campos do formulário em um objeto JavaScript. */
function dadosFormulario(formulario) {
    return Object.fromEntries(new FormData(formulario).entries());
}

/** FormData lê os valores como texto; converte os campos numéricos antes do envio. */
function converterCamposNumericos(dados, chaves) {
    chaves.forEach(chave => {
        if (dados[chave] !== undefined && dados[chave] !== "") {
            dados[chave] = Number(dados[chave]);
        }
    });
    return dados;
}

// Os botões de consulta executam a função correspondente e exibem erros na área de avisos.
elemento("atualizarEventos").onclick = () => carregarEventos().catch(erro => notificar(erro.message, true));
elemento("filtrarEventos").onclick = () => carregarEventos().catch(erro => notificar(erro.message, true));
elemento("atualizarParticipantes").onclick = () => carregarParticipantes().catch(erro => notificar(erro.message, true));
elemento("filtrarParticipantes").onclick = () => carregarParticipantes().catch(erro => notificar(erro.message, true));
elemento("atualizarCupons").onclick = () => carregarCupons().catch(erro => notificar(erro.message, true));
elemento("atualizarPedidos").onclick = () => carregarPedidos().catch(erro => notificar(erro.message, true));
elemento("filtrarPedidos").onclick = () => carregarPedidos().catch(erro => notificar(erro.message, true));
elemento("consultarRelatorio").onclick = () => carregarRelatorio().catch(erro => notificar(erro.message, true));
elemento("consultarAuditoria").onclick = () => carregarAuditoria().catch(erro => notificar(erro.message, true));

// Cadastro de evento: impede o recarregamento padrão do formulário e envia JSON por POST.
elemento("formularioEvento").onsubmit = async evento => {
    evento.preventDefault();
    try {
        const dados = converterCamposNumericos(dadosFormulario(evento.target), ["capacidade", "preco_unitario_centavos"]);
        await chamarApi("/api/eventos", { method: "POST", body: JSON.stringify(dados) });
        // Limpa os campos somente após a confirmação da API e atualiza a listagem.
        evento.target.reset();
        notificar("Evento cadastrado.");
        await carregarEventos();
    } catch (erro) {
        notificar(erro.message, true);
    }
};

// Cadastro de participante: o servidor verifica o formato e a duplicidade do e-mail.
elemento("formularioParticipante").onsubmit = async evento => {
    evento.preventDefault();
    try {
        await chamarApi("/api/participantes", { method: "POST", body: JSON.stringify(dadosFormulario(evento.target)) });
        evento.target.reset();
        notificar("Participante cadastrado.");
        await carregarParticipantes();
    } catch (erro) {
        notificar(erro.message, true);
    }
};

// Cadastro de cupom: prepara os tipos numérico e booleano exigidos pelo contrato da API.
elemento("formularioCupom").onsubmit = async evento => {
    evento.preventDefault();
    try {
        const dados = converterCamposNumericos(dadosFormulario(evento.target), ["valor", "maximo_usos"]);
        dados.ativo = dados.ativo === "true";
        await chamarApi("/api/cupons", { method: "POST", body: JSON.stringify(dados) });
        evento.target.reset();
        notificar("Cupom cadastrado.");
        await carregarCupons();
    } catch (erro) {
        notificar(erro.message, true);
    }
};

// Registro de pedido: envia os identificadores, a quantidade e o cupom opcional.
elemento("formularioPedido").onsubmit = async evento => {
    evento.preventDefault();
    try {
        const dados = converterCamposNumericos(dadosFormulario(evento.target), ["id_evento", "id_participante", "quantidade"]);
        if (!dados.codigo_cupom) delete dados.codigo_cupom;
        await chamarApi("/api/pedidos", { method: "POST", body: JSON.stringify(dados) });
        evento.target.reset();
        notificar("Pedido registrado.");
        // Uma venda pode alterar os dados tanto do pedido quanto do evento.
        await carregarPedidos();
        await carregarEventos();
    } catch (erro) {
        notificar(erro.message, true);
    }
};

// Check-in: utiliza o identificador como parâmetro do caminho e exibe o retorno da operação.
elemento("formularioEntrada").onsubmit = async evento => {
    evento.preventDefault();
    try {
        const idPedido = Number(elemento("idPedidoEntrada").value);
        const resposta = await chamarApi(`/api/pedidos/${idPedido}/entrada`, { method: "POST", body: "{}" });
        notificar(resposta.mensagem);
        evento.target.reset();
    } catch (erro) {
        notificar(erro.message, true);
    }
};

// A seleção de perfil é lida a cada chamada, permitindo comparar permissões durante os testes.
elemento("perfil").addEventListener("change", () => notificar(`Perfil de teste alterado para ${perfilAtual()}.`));

// A primeira tela apresenta os eventos sem exigir que o usuário clique em um botão.
carregarEventos().catch(erro => notificar(erro.message, true));
