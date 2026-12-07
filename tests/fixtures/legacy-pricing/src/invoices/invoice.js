const pricing = require("../legacy/pricing");

function invoiceLines(cart, customer, country) {
  const p = pricing.price(cart, customer, country);
  return [
    ["Subtotal", pricing.formatPrice(p.subtotal, "USD")],
    ["Tax", pricing.formatPrice(p.tax, "USD")],
    ["Total", pricing.formatPrice(p.total, "USD")],
  ];
}

module.exports = { invoiceLines, rates: pricing.TAX_RATES };
