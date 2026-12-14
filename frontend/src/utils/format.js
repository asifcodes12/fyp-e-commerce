// Utils: formatting, perfume pricing and live-search matching (one job each).
export const fmt = (n) => 'PKR ' + Number(n||0).toLocaleString('en-PK');
export function sizePrice(product, size) {
  return product.category === 'Perfumes' && size === '100ml' ? product.price + 1500 : product.price;
}
export function searchProducts(products, query) {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const score = (p) => {
    const name=p.name.toLowerCase(), cat=p.category.toLowerCase();
    const colors=(p.colors||[]).map(c=>c.name.toLowerCase()).join(' ');
    if (name.startsWith(q)) return 0;
    if (name.split(' ').some(w=>w.startsWith(q))) return 1;
    if (name.includes(q)) return 2;
    if (cat.includes(q) || colors.includes(q)) return 3;
    if ((p.description||'').toLowerCase().includes(q)) return 4;
    return 99;
  };
  return products.map(p=>[score(p),p]).filter(([s])=>s<99).sort((a,b)=>a[0]-b[0]||a[1].id-b[1].id).map(([,p])=>p);
}
export const stars = (rating) => '★★★★★☆☆☆☆☆'.slice(5-Math.round(rating),10-Math.round(rating));
