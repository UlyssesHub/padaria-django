(function () {
  "use strict";

  document.querySelectorAll(".menu-botao").forEach(function (botao) {
    botao.addEventListener("click", function () {
      var menu = document.getElementById(botao.getAttribute("aria-controls"));
      var aberto = menu.classList.toggle("aberto");
      botao.setAttribute("aria-expanded", aberto ? "true" : "false");
    });
  });

  document.querySelectorAll(".mensagem").forEach(function (msg) {
    var fechar = function () { msg.remove(); };
    var botao = msg.querySelector("button");
    if (botao) botao.addEventListener("click", fechar);
    setTimeout(fechar, 6000);
  });

  document.querySelectorAll("[data-quantidade]").forEach(function (grupo) {
    var campo = grupo.querySelector("input");
    grupo.querySelectorAll("button[data-passo]").forEach(function (botao) {
      botao.addEventListener("click", function () {
        var minimo = parseInt(campo.min || "0", 10);
        var maximo = parseInt(campo.max || "99", 10);
        var valor = (parseInt(campo.value, 10) || 0) + parseInt(botao.dataset.passo, 10);
        campo.value = Math.min(maximo, Math.max(minimo, valor));
        if (grupo.hasAttribute("data-enviar")) grupo.closest("form").submit();
      });
    });
    if (grupo.hasAttribute("data-enviar")) {
      campo.addEventListener("change", function () { grupo.closest("form").submit(); });
    }
  });

  var checkout = document.querySelector("[data-checkout]");
  if (checkout) {
    var moeda = function (valor) {
      return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
    };
    var subtotal = parseFloat(checkout.dataset.subtotal);
    var taxa = parseFloat(checkout.dataset.taxa);
    var blocoEndereco = checkout.querySelector("[data-endereco]");
    var linhaTaxa = checkout.querySelector("[data-taxa]");
    var linhaTotal = checkout.querySelector("[data-total]");

    var atualizar = function () {
      var marcado = checkout.querySelector("input[name=tipo_entrega]:checked");
      var entrega = marcado && marcado.value === "entrega";
      blocoEndereco.hidden = !entrega;
      var valorTaxa = entrega ? taxa : 0;
      linhaTaxa.textContent = entrega ? (taxa > 0 ? moeda(taxa) : "Grátis") : "—";
      linhaTotal.textContent = moeda(subtotal + valorTaxa);
    };
    checkout.querySelectorAll("input[name=tipo_entrega]").forEach(function (opcao) {
      opcao.addEventListener("change", atualizar);
    });
    atualizar();

    var abas = checkout.querySelectorAll("[data-aba-dia]");
    var paineis = checkout.querySelectorAll("[data-painel-dia]");
    var mostrarDia = function (numero) {
      abas.forEach(function (aba) { aba.classList.toggle("ativo", aba.dataset.abaDia === numero); });
      paineis.forEach(function (painel) { painel.hidden = painel.dataset.painelDia !== numero; });
    };
    abas.forEach(function (aba) {
      aba.addEventListener("click", function () { mostrarDia(aba.dataset.abaDia); });
    });
    var escolhido = checkout.querySelector("input[name=agendamento]:checked");
    var painelInicial = escolhido ? escolhido.closest("[data-painel-dia]") : paineis[0];
    if (painelInicial) mostrarDia(painelInicial.dataset.painelDia);
  }
})();
