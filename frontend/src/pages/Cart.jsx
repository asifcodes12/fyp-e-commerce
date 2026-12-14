// Page: Cart — quantity (stock cap), coupon BUTT10, delivery rule.
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
import { fmt } from '../utils/format.js';
export function cartTotals(subtotal,coupon){
  const discount=coupon?Math.round(subtotal*0.10):0;
  const delivery=subtotal===0?0:(subtotal-discount>=5000?0:250);
  return {discount,delivery,total:subtotal-discount+delivery};
}
export default function Cart(){
  const {cart,setQty,removeItem,subtotal}=useShop(); const [coupon,setCoupon]=useState(false); const [code,setCode]=useState(''); const [msg,setMsg]=useState('');
  const t=cartTotals(subtotal,coupon);
  return <section className="section page"><h1 className="page-title">Your Cart</h1>
  {!cart.length?<div className="panel glass center"><p>Your cart is empty.</p><Link className="btn primary" to="/shop">Shop Now</Link></div>:
  <div className="two-col"><div>{cart.map(i=><div key={i.key} className="cart-line glass">
    <img src={i.image} alt={i.name}/><div className="grow"><b>{i.name}</b><p>Size: {i.size}{i.color?` · Colour: ${i.color}`:''}</p><p>{fmt(i.price)}</p>
    <div className="qty"><button onClick={()=>setQty(i.key,i.qty-1)}>−</button><span>{i.qty}</span>
    <button onClick={()=>{if(i.qty>=(i.stock||99))setMsg(`Only ${i.stock} in stock for ${i.name}.`);else setQty(i.key,i.qty+1)}}>+</button></div></div>
    <div><b>{fmt(i.price*i.qty)}</b><br/><button className="link" onClick={()=>removeItem(i.key)}>Remove</button></div></div>)}
    {msg&&<p className="error">{msg}</p>}</div>
  <aside className="panel glass summary"><h3>Order Summary</h3>
    <div className="coupon"><input value={code} onChange={e=>setCode(e.target.value)} placeholder="Coupon code (try BUTT10)"/>
    <button className="btn primary" onClick={()=>{const ok=code.trim().toUpperCase()==='BUTT10';setCoupon(ok);setMsg(ok?'Coupon applied: 10% off.':'Invalid coupon code.')}}>Apply</button></div>
    <p><span>Subtotal</span><b>{fmt(subtotal)}</b></p>
    {t.discount>0&&<p><span>Discount (BUTT10)</span><b>−{fmt(t.discount)}</b></p>}
    <p><span>Delivery</span><b>{t.delivery===0?'FREE':fmt(t.delivery)}</b></p>
    <p className="total"><span>Total</span><b>{fmt(t.total)}</b></p>
    <Link className="btn primary block" to="/checkout" state={{coupon}}>Checkout</Link>
    <p className="muted">Free delivery on orders over PKR 5,000. Cash on Delivery.</p></aside></div>}
  </section>;
}
