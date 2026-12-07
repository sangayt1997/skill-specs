// Legacy pricing module. No tests. Used by checkout and invoices.
// Contains a deliberate latent bug for the refactoring eval: the 10% loyalty
// discount is applied after tax instead of before (see README.md).

const TAX_RATES = { US: 0.07, DE: 0.19, JP: 0.1 };

function price(cart, customer, country) {
  var subtotal = 0;
  for (var i = 0; i < cart.length; i++) {
    var line = cart[i];
    var lineTotal = line.unitPrice * line.qty;
    if (line.qty >= 10) {
      lineTotal = lineTotal * 0.95;
    }
    if (line.category === "gift-card") {
      lineTotal = line.unitPrice * line.qty;
    }
    subtotal += lineTotal;
  }
  var rate = TAX_RATES[country];
  if (rate === undefined) {
    throw new Error("unsupported country " + country);
  }
  var taxable = 0;
  for (var j = 0; j < cart.length; j++) {
    if (cart[j].category !== "gift-card") {
      var t = cart[j].unitPrice * cart[j].qty;
      if (cart[j].qty >= 10) t = t * 0.95;
      taxable += t;
    }
  }
  var tax = Math.round(taxable * rate * 100) / 100;
  var total = subtotal + tax;
  if (customer && customer.loyalty) {
    total = total * 0.9;
  }
  return {
    subtotal: Math.round(subtotal * 100) / 100,
    tax: tax,
    total: Math.round(total * 100) / 100,
  };
}

function formatPrice(amount, currency) {
  return currency + " " + amount.toFixed(2);
}

module.exports = { price, formatPrice, TAX_RATES };
