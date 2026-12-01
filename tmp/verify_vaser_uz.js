const fs = require("fs");
const vm = require("vm");
function load(path, key) {
  const c = { window: {} };
  vm.createContext(c);
  vm.runInContext(fs.readFileSync(path, "utf8"), c);
  return c.window[key];
}
const i18n = load("i18n-prices.js", "NEURON_PRICE_I18N");
const js = load("price-data.js", "NEURON_PRICES");
const json = JSON.parse(fs.readFileSync("price-data.json", "utf8"));
const html = fs.readFileSync("index.html", "utf8");
const emb = JSON.parse(html.match(/window\.NEURON_PRICES = (\{.*?\});/s)[1]);
const badUz = Object.entries(i18n.items).filter(([, v]) => /vaser васер|\sвасер$/i.test(v));
const badEmb = emb.items.filter((i) => /vaser васер|\sвасер$/i.test(i.name_uz || ""));
console.log("bad uz i18n", badUz.length, "bad emb", badEmb.length);
console.log("counts", js.items.length, json.items.length, emb.items.length);
const coreEqual =
  js.items.length === json.items.length &&
  js.items.every(
    (it, i) =>
      it.category === json.items[i].category &&
      it.name === json.items[i].name &&
      it.price === json.items[i].price &&
      it.category === emb.items[i].category &&
      it.name === emb.items[i].name &&
      it.price === emb.items[i].price
  );
console.log("core equal", coreEqual);
console.log("hay alias present", html.includes('? "васер" : ""'));
function match(q) {
  q = q.toLowerCase();
  return emb.items.filter((i) => {
    const base = [i.name, i.name_ru, i.name_uz, i.name_en, i.category, i.category_ru, i.category_uz, i.category_en, i.price].join(" ");
    const extra = /vaser/i.test(base) ? " васер" : "";
    return (base + extra).toLowerCase().includes(q);
  }).length;
}
console.log("search vaser", match("vaser"), "васер", match("васер"));
console.log("vibro uz", emb.items.find((i) => /Vibro/.test(i.name)).name_uz);
