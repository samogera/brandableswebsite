// Pre-render every page to static HTML with the same runtime the browser uses.
const fs = require('fs');
const DC = require('./runtime/dc.js');
const [, , inFile, outFile, extraFile] = process.argv;
const job = JSON.parse(fs.readFileSync(inFile, 'utf8'));

function comp(logic) {
  return new Function('DCLogic', logic + '\nreturn Component;')(DC.DCLogic);
}

const CookieComp = comp(job.cookie.logic);
const cookieHTML = DC.ssr(job.cookie.tree, CookieComp);
const out = {};
const extra = {};
for (const [name, p] of Object.entries(job.pages)) {
  const Comp = comp(p.logic);
  out[name] = DC.ssr(p.tree, Comp, { Cookie: cookieHTML });
  const inst = new Comp({});
  const vals = inst.renderVals();
  if (name === 'Contact') extra.faqs = vals.faqs.map((f) => [f.q, f.a]);
  if (name === 'Services') extra.services = vals.services.map((s) => ({ title: s.title, body: s.body, tags: s.tags }));
  if (name === 'Shop') {
    const cats = ['Apparel', 'Bags', 'Stationery', 'Merchandise', 'Electronics'];
    extra.products = [];
    for (const c of cats) {
      inst.state = Object.assign({}, inst.state, { cat: c });
      for (const it of inst.renderVals().items) extra.products.push({ name: it.name, cat: c, img: it.img || '' });
    }
  }
}
fs.writeFileSync(outFile, JSON.stringify(out));
fs.writeFileSync(extraFile, JSON.stringify(extra));
console.log('rendered', Object.keys(out).length, 'pages');
