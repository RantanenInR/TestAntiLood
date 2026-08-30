const tableBody = document.querySelector("#ticks");
const status = document.querySelector("#status");

function number(value) {
  return new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 8 }).format(value);
}

async function updateTicks() {
  try {
    const response = await fetch("/api/market-data/latest?limit=50");
    if (!response.ok) throw new Error("API unavailable");
    const ticks = await response.json();
    tableBody.replaceChildren(...ticks.map((tick) => {
      const row = document.createElement("tr");
      [tick.exchange, tick.symbol, number(tick.price), number(tick.quote_volume),
        new Date(tick.recorded_at).toLocaleString("ru-RU")].forEach((value) => {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.append(cell);
      });
      return row;
    }));
    status.textContent = `Обновлено: ${new Date().toLocaleTimeString("ru-RU")}`;
  } catch (error) {
    status.textContent = "Нет данных: проверьте сервис и подключение к бирже";
  }
}

updateTicks();
setInterval(updateTicks, 5000);
