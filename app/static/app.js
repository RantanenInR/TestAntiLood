const status = document.querySelector("#status");
const chart = document.querySelector("#orderbook-chart");
const orderBookSummary = document.querySelector("#orderbook-summary");
const bidTable = document.querySelector("#largest-bids");
const askTable = document.querySelector("#largest-asks");
const svgNamespace = "http://www.w3.org/2000/svg";

function number(value) {
  return new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 8 }).format(value);
}

function svgElement(name, attributes = {}) {
  const element = document.createElementNS(svgNamespace, name);
  Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
  return element;
}

function renderLargestOrders(target, orders) {
  target.replaceChildren(...orders.map((order) => {
    const row = document.createElement("tr");
    ["$" + number(order.price), number(order.quantity), "$" + number(order.notional)].forEach((value) => {
      const cell = document.createElement("td");
      cell.textContent = value;
      row.append(cell);
    });
    return row;
  }));
}

function renderOrderBook(snapshot) {
  const width = Math.max(chart.clientWidth, 320);
  const height = 350;
  const margin = { top: 38, right: 22, bottom: 48, left: 52 };
  const plotWidth = width - margin.left - margin.right;
  const center = margin.top + (height - margin.top - margin.bottom) / 2;
  const allBins = [...snapshot.bids, ...snapshot.asks];
  const maxNotional = Math.max(...allBins.map((bin) => Number(bin.notional)), 1);
  const x = (value) => margin.left + ((value - Number(snapshot.min_price)) / (Number(snapshot.max_price) - Number(snapshot.min_price))) * plotWidth;
  const ySize = (notional) => (Number(notional) / maxNotional) * (center - margin.top - 12);
  const svg = svgElement("svg", { viewBox: `0 0 ${width} ${height}`, role: "img" });
  const svgTitle = svgElement("title");
  svgTitle.textContent = "Ликвидность лимитных ордеров BTCUSDT";
  svg.append(svgTitle);
  svg.append(svgElement("line", { x1: margin.left, x2: width - margin.right, y1: center, y2: center, class: "orderbook-zero" }));

  [snapshot.min_price, 67500, 75000, 82500, snapshot.max_price].forEach((price) => {
    const position = x(Number(price));
    svg.append(svgElement("line", { x1: position, x2: position, y1: margin.top, y2: height - margin.bottom, class: "orderbook-grid" }));
    const label = svgElement("text", { x: position, y: height - 20, class: "orderbook-axis", "text-anchor": "middle" });
    label.textContent = "$" + number(price);
    svg.append(label);
  });

  const drawBins = (bins, side) => bins.forEach((bin) => {
    const start = x(Number(bin.price_from));
    const end = x(Math.min(Number(bin.price_to), Number(snapshot.max_price)));
    const size = ySize(bin.notional);
    const rectangle = svgElement("rect", {
      x: start + 1,
      y: side === "bid" ? center - size : center,
      width: Math.max(end - start - 2, 2),
      height: size,
      class: side === "bid" ? "orderbook-bid" : "orderbook-ask",
    });
    const title = svgElement("title");
    title.textContent = `${side === "bid" ? "Покупка" : "Продажа"}: $${number(bin.price_from)}–$${number(bin.price_to)} · ${number(bin.quantity)} BTC · $${number(bin.notional)} USDT`;
    rectangle.append(title);
    svg.append(rectangle);
  });
  drawBins(snapshot.bids, "bid");
  drawBins(snapshot.asks, "ask");

  if (Number(snapshot.current_price) >= Number(snapshot.min_price) && Number(snapshot.current_price) <= Number(snapshot.max_price)) {
    const currentX = x(Number(snapshot.current_price));
    svg.append(svgElement("line", { x1: currentX, x2: currentX, y1: margin.top - 8, y2: height - margin.bottom, class: "orderbook-current" }));
    const label = svgElement("text", { x: currentX, y: 18, class: "orderbook-current-label", "text-anchor": "middle" });
    label.textContent = "Текущая цена $" + number(snapshot.current_price);
    svg.append(label);
  }

  ["Покупки — сумма заявок", "Продажи — сумма заявок"].forEach((text, index) => {
    const label = svgElement("text", { x: margin.left, y: index === 0 ? margin.top - 10 : height - margin.bottom + 16, class: "orderbook-side-label" });
    label.textContent = text;
    svg.append(label);
  });
  chart.replaceChildren(svg);
}

async function updateOrderBook() {
  try {
    const response = await fetch("/api/order-book?symbol=BTCUSDT&min_price=60000&max_price=90000&bin_size=500");
    if (!response.ok) throw new Error("order book unavailable");
    const snapshot = await response.json();
    renderOrderBook(snapshot);
    renderLargestOrders(bidTable, snapshot.largest_bids);
    renderLargestOrders(askTable, snapshot.largest_asks);
    orderBookSummary.textContent = `Цена: $${number(snapshot.current_price)} · ${snapshot.bid_order_count} покупок и ${snapshot.ask_order_count} продаж в диапазоне · срез ${new Date(snapshot.fetched_at).toLocaleTimeString("ru-RU")}`;
    status.textContent = `Обновлено: ${new Date(snapshot.fetched_at).toLocaleTimeString("ru-RU")}`;
  } catch (error) {
    orderBookSummary.textContent = "Стакан Binance временно недоступен. Повторяем попытку…";
    status.textContent = "Ошибка обновления";
  }
}

updateOrderBook();
setInterval(updateOrderBook, 15000);
