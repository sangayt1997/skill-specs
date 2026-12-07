const { price, formatPrice } = require("../legacy/pricing");

function checkoutSummary(cart, customer, country) {
  const p = price(cart, customer, country);
  return "Total: " + formatPrice(p.total, "USD");
}

module.exports = { checkoutSummary };
