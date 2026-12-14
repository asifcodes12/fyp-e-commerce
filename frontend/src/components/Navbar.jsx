// Component: professional glass header + live search from first letter.
import { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
import { fmt, searchProducts } from '../utils/format.js';
import { currentUser } from '../services/authService.js';
export default function Navbar(){
  const {products,count,wishlist,openProduct}=useShop();
  const [q,setQ]=useState(''); const [open,setOpen]=useState(false); const [menu,setMenu]=useState(false);
  const navigate=useNavigate(); const results=searchProducts(products,q).slice(0,6); const user=currentUser();
  const go=(path)=>{setMenu(false);navigate(path)};
  return <><div className="announce">Free delivery on orders over PKR 5,000 · Cash on Delivery across Pakistan · Delivery in 3–5 working days</div>
  <header className="header glass-strong">
    <Link className="logo" to="/"><span className="logo-mark">B</span><span>Butt Outfits<small>Clothes & Perfumes</small></span></Link>
    <nav className="nav">
      <NavLink to="/">Home</NavLink><NavLink to="/shop">Shop</NavLink><NavLink to="/men">Men</NavLink>
      <NavLink to="/women">Women</NavLink><NavLink to="/perfumes">Perfumes</NavLink><NavLink to="/sale">Sale</NavLink>
      {user?.role==='admin'&&<NavLink to="/admin">Admin</NavLink>}
    </nav>
    <div className="search-wrap">
      <div className="search glass">
        <span>⌕</span>
        <input value={q} placeholder="Search hoodies, shirts, perfumes..."
          onChange={e=>{setQ(e.target.value);setOpen(true)}} onFocus={()=>setOpen(true)}
          onKeyDown={e=>{if(e.key==='Enter'){setOpen(false);navigate('/shop?q='+encodeURIComponent(q))}}} />
        {q&&<button aria-label="Clear search" onClick={()=>setQ('')}>×</button>}
      </div>
      {open&&q&&<div className="suggest glass-strong">
        {results.length?results.map(p=><button key={p.id} onClick={()=>{setOpen(false);setQ('');openProduct(p)}}>
          <img src={p.image} alt={p.name}/><span><b>{p.name}</b><small>{p.category}</small></span><strong>{fmt(p.price)}</strong></button>)
        :<div className="no-result">No products found for “{q}”</div>}
      </div>}
    </div>
    <div className="icons">
      <Link to={user?'/shop':'/login'} aria-label="Account">👤</Link>
      <Link to="/wishlist" aria-label="Wishlist">♡<b>{wishlist.length}</b></Link>
      <Link to="/cart" aria-label="Cart">🛒<b>{count}</b></Link>
      <button className="burger" onClick={()=>setMenu(!menu)} aria-label="Menu">☰</button>
    </div>
    {menu&&<div className="mobile-menu glass-strong">
      {[['Home','/'],['Shop','/shop'],['Men','/men'],['Women','/women'],['Perfumes','/perfumes'],['Sale','/sale'],['Wishlist','/wishlist'],['Cart','/cart'],[user?'Account':'Login','/login']].map(([l,p])=><button key={p+l} onClick={()=>go(p)}>{l}</button>)}
      {user?.role==='admin'&&<button onClick={()=>go('/admin')}>Admin</button>}
    </div>}
  </header></>;
}
