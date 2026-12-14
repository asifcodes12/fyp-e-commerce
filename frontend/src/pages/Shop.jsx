// Page: Shop — full catalogue with left filter sidebar, live search and price sort.
import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
import ProductCard from '../components/ProductCard.jsx';
import { searchProducts } from '../utils/format.js';
const TITLES={All:'All Products','Men Clothes':'Men Clothes','Women Clothes':'Women Clothes',Perfumes:'Perfumes',Sale:'Sale — Under PKR 5,000'};
export default function Shop({category='All'}){
  const {products,showToast}=useShop(); const [params]=useSearchParams();
  const [q,setQ]=useState(params.get('q')||''); const [cat,setCat]=useState(category); const [sort,setSort]=useState(false);
  useEffect(()=>{setCat(category)},[category]);
  const count=c=>c==='All'?products.length:c==='Sale'?products.filter(p=>p.price<5000).length:products.filter(p=>p.category===c).length;
  const pick=c=>{setCat(c);showToast?.(`${TITLES[c]} — ${count(c)} products`);document.getElementById('shop-grid')?.scrollIntoView({behavior:'smooth'})};
  const items=useMemo(()=>{
    let list=cat==='All'?products:cat==='Sale'?products.filter(p=>p.price<5000):products.filter(p=>p.category===cat);
    if(q) list=searchProducts(list,q);
    return sort?[...list].sort((a,b)=>a.price-b.price):list;
  },[products,cat,q,sort]);
  return <section className="section page">
  <div className="shop-banner glass"><p className="crumb">Home / Shop</p><h1 className="page-title">Shop — The Full Catalogue</h1>
  <p className="muted">{TITLES[cat]} · {items.length} products. Tap a product to choose size and colour.</p></div>
  <div className="shop-layout">
    <aside className="shopside glass" aria-label="Category filters">
      {Object.keys(TITLES).map(c=><button key={c} type="button" className={'sidecat'+(cat===c?' active':'')} onClick={()=>pick(c)}><span>{TITLES[c]}</span><b>{count(c)}</b></button>)}
    </aside>
    <div>
      <div className="toolbar glass">
        <div className="search glass"><span>⌕</span><input value={q} onChange={e=>setQ(e.target.value)} placeholder="Search hoodies, shirts, perfumes..."/>
        {q&&<button onClick={()=>setQ('')} aria-label="Clear search">×</button>}</div>
        <button className={'chip'+(sort?' active':'')} onClick={()=>setSort(!sort)}>Price: Low to High</button>
      </div>
      {items.length?<div className="grid" id="shop-grid">{items.map(p=><ProductCard key={p.id} product={p}/>)}</div>
      :<div className="panel glass center"><h3>No products found</h3><p>Try another search word.</p><button className="btn primary" onClick={()=>{setQ('');setCat('All')}}>Clear Search</button></div>}
    </div>
  </div>
  </section>;
}
