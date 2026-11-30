const simulateButton = document.querySelector("#simulate-button");
const closeButton = document.querySelector("#close-button");
const resetButton = document.querySelector("#reset-button");
const notice = document.querySelector("#notice");
const rows = document.querySelector("#customer-rows");
const initialState = JSON.parse(document.querySelector("#initial-state").textContent);

const money = (value) => new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
}).format(value);

function setClosed(closed) {
  simulateButton.disabled = closed;
  closeButton.hidden = closed;
  resetButton.hidden = !closed;
  document.querySelector("#shift-status").textContent = closed ? "Expediente encerrado" : "Expediente aberto";
  document.querySelector(".status-dot").classList.toggle("is-closed", closed);
}

function renderCustomers(customers) {
  rows.replaceChildren();
  for (const customer of customers) {
    const row = document.createElement("tr");
    const basket = Object.entries(customer.carrinho)
      .filter(([, quantity]) => quantity > 0)
      .map(([product, quantity]) => `${quantity} ${product}`)
      .join(" · ");
    const cells = [
      `#${String(customer.id).padStart(2, "0")}`,
      basket || "Carrinho vazio",
      money(customer.total),
      money(customer.dinheiro),
    ];
    for (const [index, value] of cells.entries()) {
      const cell = document.createElement("td");
      cell.textContent = value;
      if (index === 1) cell.className = "basket";
      if (index > 1) cell.className = "money";
      row.append(cell);
    }
    const statusCell = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = `badge ${customer.pagamento_aprovado ? "badge-paid" : "badge-denied"}`;
    badge.textContent = customer.pagamento_aprovado ? "Aprovado" : "Recusado";
    statusCell.append(badge);
    row.append(statusCell);
    rows.append(row);
  }
}

function renderResult(result) {
  renderCustomers(result.clientes);
  document.querySelector("#metric-customers").textContent = result.resumo.atendidos;
  document.querySelector("#metric-approved").textContent = `${result.resumo.aprovados} / ${result.resumo.atendidos}`;
  document.querySelector("#day-revenue").textContent = money(result.resumo.total_vendido);
  document.querySelector("#result-count").textContent = `${result.resumo.atendidos} CLIENTES NO TURNO`;
}

document.querySelector("#metric-days").textContent = initialState.turnos_trabalhados;
document.querySelector("#day-label").textContent = `DIA ${String(initialState.turnos_trabalhados + 1).padStart(2, "0")}`;
document.querySelector("#metric-revenue").textContent = money(initialState.receita_total);
setClosed(initialState.expediente_encerrado);
if (initialState.ultimo_resultado) {
  renderResult(initialState.ultimo_resultado);
} else {
  document.querySelector("#day-revenue").textContent = money(0);
}

async function postJson(url) {
  const response = await fetch(url, { method: "POST" });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.erro || "Nao foi possivel concluir a operacao.");
  return payload;
}

simulateButton.addEventListener("click", async () => {
  simulateButton.disabled = true;
  simulateButton.textContent = "Processando...";
  notice.textContent = "";
  try {
    const result = await postJson("/api/simular");
    renderResult(result);
    document.querySelector("#metric-days").textContent = result.turnos_trabalhados;
    document.querySelector("#day-label").textContent = `DIA ${String(result.turnos_trabalhados + 1).padStart(2, "0")}`;
    document.querySelector("#metric-revenue").textContent = money(result.receita_total);
  } catch (error) {
    notice.textContent = error.message;
  } finally {
    simulateButton.innerHTML = '<span class="button-icon" aria-hidden="true">＋</span> Simular dia';
    simulateButton.disabled = false;
  }
});

closeButton.addEventListener("click", async () => {
  try {
    await postJson("/api/encerrar");
    setClosed(true);
    notice.textContent = "Expediente encerrado.";
    notice.style.color = "var(--forest-soft)";
  } catch (error) {
    notice.textContent = error.message;
  }
});

resetButton.addEventListener("click", async () => {
  try {
    await postJson("/api/reiniciar");
    setClosed(false);
    rows.innerHTML = '<tr class="empty-row"><td colspan="5"><span class="empty-mark">—</span>Nenhum atendimento registrado ainda.</td></tr>';
    document.querySelector("#metric-days").textContent = "0";
    document.querySelector("#metric-customers").textContent = "0";
    document.querySelector("#metric-approved").textContent = "0";
    document.querySelector("#metric-revenue").textContent = money(0);
    document.querySelector("#day-revenue").textContent = money(0);
    document.querySelector("#day-label").textContent = "DIA 01";
    document.querySelector("#result-count").textContent = "AGUARDANDO TURNO";
    notice.textContent = "Caixa reaberto.";
    notice.style.color = "var(--forest-soft)";
  } catch (error) {
    notice.textContent = error.message;
  }
});