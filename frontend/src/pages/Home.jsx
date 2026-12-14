// Page: Home — showcase only. Full catalogue lives on Shop page.
import { Link } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
import ProductCard from '../components/ProductCard.jsx';
export default function Home(){
  const {products,openProduct}=useShop();
  const byId=id=>products.find(p=>p.id===id);
  const featured=[1,9,5,2].map(byId).filter(Boolean);
  const best=[1,9,5].map(byId).filter(Boolean);
  return <>
  <section className="hero glass">
    <div><p className="eyebrow">Butt Outfits · Clothes & Perfumes</p><h1>New Collection</h1>
    <p className="hero-sub">Premium clothing and long-lasting perfumes — 11 Men, 6 Women and 5 Perfumes, with Cash on Delivery across Pakistan.</p>
    <div className="row"><Link className="btn primary" to="/shop">Shop Now</Link><Link className="btn ghost" to="/perfumes">Explore Perfumes</Link></div>
    <div className="trust"><span>Free delivery over PKR 5,000</span><span>Cash on Delivery</span><span>7-Day Easy Exchange</span></div></div>
    <div className="stage">
      {[1,9,5].map((id,i)=>{const p=byId(id);return p&&<button key={id} className={'fcard fc'+(i+1)} onClick={()=>openProduct(p)}><img src={p.image} alt={p.name}/><span className="tag"><b>{p.name}</b><span>PKR {p.price.toLocaleString()}</span></span></button>})}
    </div>
  </section>
  <div className="strip glass"><span><b>Free delivery</b> over PKR 5,000</span><span>Cash on Delivery</span><span>7-Day Easy Exchange</span><span>Delivery in 3–5 days</span></div>
  <section className="section"><div className="sec-head"><div><h2>Shop by Category</h2><p>Three collections — 11 Men, 6 Women and 5 Perfumes. Full catalogue is on the Shop page.</p></div></div>
    <div className="cats">
      {[['Men Clothes','Hoodie, kurta, shalwar kameez, shirts, jeans & more','/men',18],['Women Clothes','Dress, kurti, abaya, top, shawl & denim jacket','/women',5],['Perfumes','Oud, fresh, rose, vanilla & musk','/perfumes',9]].map(([t,s,to,id])=>(
      <Link key={t} className="cat glass" to={to}><img src={byId(id)?.image} alt={t}/><div><h3>{t}</h3><p>{s}</p></div></Link>))}
    </div></section>
  <section className="section reveal"><div className="sec-head"><div><h2>Featured Highlights</h2><p>Four signature pieces. See all 22 products on the Shop page.</p></div><Link className="btn ghost" to="/shop">View Full Catalogue</Link></div>
    <div className="grid">{featured.map(p=><ProductCard key={p.id} product={p}/>)}</div></section>
  <section className="section"><div className="sec-head"><div><h2>Best Sellers</h2><p>Customer favourites, in short.</p></div></div>
    <div className="best-list">{best.map(p=><button key={p.id} className="best-row glass" onClick={()=>openProduct(p)}><img src={p.image} alt={p.name}/><span><b>{p.name}</b><small>{p.category} · ★ {p.rating}</small></span><b>PKR {p.price.toLocaleString()}</b></button>)}</div></section>
  <section className="section"><div className="promo glass"><div className="promo-img"><img src={byId(20)?.image} alt="New men's arrivals"/></div>
    <div className="promo-body"><p className="eyebrow">New In</p><h3>Kurta, Shalwar Kameez, T-Shirt, Polo & Knit Sweater</h3><p>Five new men's pieces have joined the collection.</p><Link className="btn primary" to="/men">Shop Men</Link></div></div></section>
  <section className="section"><div className="sec-head"><div><h2>Perfume Scent Guide</h2><p>Choose your scent.</p></div><Link className="btn ghost" to="/perfumes">Shop Perfumes</Link></div>
    <div className="reviews">{products.filter(p=>p.category==='Perfumes').map(p=><button key={p.id} className="review glass scent" onClick={()=>openProduct(p)}><b>{p.name}</b><p>{p.description}</p><span>PKR {p.price.toLocaleString()} · 50ml</span></button>)}</div></section>
  <section className="section"><div className="sec-head"><div><h2>Customer Reviews</h2><p>What our customers say about Butt Outfits.</p></div></div>
    <div className="reviews">{[['★★★★★','Warm and well stitched, my winter staple now.','Ahmed R. — Black Pullover Hoodie'],['★★★★★','Lasts 10+ hours, rich oud smell.','Bilal A. — Golden Amber Oud Perfume'],['★★★★★','Beautiful flow and the colour is lovely.','Mahnoor A. — Teal Midi Dress']].map(([s,t,n])=>(
    <div key={n} className="review glass"><div className="stars">{s}</div><p>“{t}”</p><b>{n}</b></div>))}</div></section>
  </>;
}
