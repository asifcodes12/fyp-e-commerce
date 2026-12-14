// Component: product popup in front of screen — size, colour (photo changes instantly), quantity, cart, wishlist.
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
import { fmt, sizePrice, stars } from '../utils/format.js';
export default function ProductModal(){
  const {selected,setSelected,addToCart,wishlist,toggleWish,cart}=useShop();
  const [size,setSize]=useState(''); const [color,setColor]=useState(''); const [qty,setQty]=useState(1); const [error,setError]=useState('');
  const navigate=useNavigate();
  useEffect(()=>{ if(selected){setSize('');setColor(selected.colors?.[0]?.name||'');setQty(1);setError('');
    selected.colors?.forEach(c=>{const i=new Image();i.src=c.image}); document.body.style.overflow='hidden';}
    else document.body.style.overflow=''; },[selected]);
  if(!selected) return null;
  const p=selected;
  const img=p.colors?.find(c=>c.name===color)?.image||p.image;
  const price=sizePrice(p,size||p.sizes[0]);
  const inCart=cart.filter(i=>i.productId===p.id).reduce((s,i)=>s+i.qty,0);
  const maxQty=Math.max(1,p.stock-inCart);
  function add(){ if(!size){setError('Please select a size first.');return;} addToCart(p,size,color,qty); setSelected(null); navigate('/cart'); }
  return <div className="overlay" onClick={()=>setSelected(null)}>
    <div className="modal glass-strong" onClick={e=>e.stopPropagation()}>
      <button className="close" onClick={()=>setSelected(null)} aria-label="Close">×</button>
      <div className="modal-img"><img src={img} alt={p.alt||p.name}/></div>
      <div className="modal-body">
        <p className="eyebrow">{p.category}</p><h2>{p.name}</h2>
        <div className="stars">{stars(p.rating)} <small>{p.rating} ({p.reviewsCount} reviews)</small></div>
        <div className="modal-price">{fmt(price)}{p.category==='Perfumes'&&<small> · 50ml {fmt(p.price)} / 100ml {fmt(p.price+1500)}</small>}</div>
        <p>{p.description}</p><p className="stock">{p.stock>0?`In stock: ${p.stock}`:'Out of stock'}</p>
        {p.colors?.length>0&&<><h4>Colour: {color}</h4><div className="row">
          {p.colors.map(c=><button key={c.name} className={'pill'+(color===c.name?' active':'')} onClick={()=>setColor(c.name)}><span className="dot" style={{background:c.hex}}></span>{c.name}</button>)}
        </div></>}
        <h4>Select Size</h4><div className="row">
          {p.sizes.map(s=><button key={s} className={'pill'+(size===s?' active':'')+(error&&!size?' err':'')} onClick={()=>{setSize(s);setError('')}}>{s}</button>)}
        </div>
        {error&&<p className="error">{error}</p>}
        <h4>Quantity</h4><div className="qty">
          <button onClick={()=>setQty(Math.max(1,qty-1))}>−</button><span>{qty}</span>
          <button onClick={()=>{ if(qty>=maxQty) setError(`Only ${p.stock} in stock — quantity cannot go higher.`); else setQty(qty+1); }}>+</button>
        </div>
        <div className="row actions">
          <button className="btn primary" onClick={add}>Add to Cart</button>
          <button className="btn ghost" onClick={()=>toggleWish(p.id)}>{wishlist.includes(p.id)?'♥ In Wishlist':'♡ Add to Wishlist'}</button>
        </div>
      </div>
    </div></div>;
}
