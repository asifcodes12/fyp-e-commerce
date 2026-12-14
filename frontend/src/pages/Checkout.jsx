// Page: Checkout — COD form validation, backend order with demo fallback, order number.
import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
import { fmt } from '../utils/format.js';
import { cartTotals } from './Cart.jsx';
import { createOrder, saveDemoOrder } from '../services/orderService.js';
export default function Checkout(){
  const {cart,subtotal,clearCart}=useShop(); const coupon=useLocation().state?.coupon||false;
  const [form,setForm]=useState({name:'',phone:'',address:'',city:''}); const [error,setError]=useState(''); const [done,setDone]=useState(null);
  const t=cartTotals(subtotal,coupon);
  async function submit(e){e.preventDefault();
    if(!form.name||!/^03\d{9}$/.test(form.phone.replace(/[\s-]/g,''))||!form.address||!form.city){setError('Please fill all fields. Phone must be a valid Pakistani mobile number, for example 03001234567.');return;}
    const payload={customer:form,items:cart.map(i=>({productId:i.backendId||i.productId,name:i.name,price:i.price,size:i.size,color:i.color,qty:i.qty})),subtotal,discount:t.discount,delivery:t.delivery,total:t.total,coupon:coupon?'BUTT10':'',paymentMethod:'Cash on Delivery'};
    let order; try{order=await createOrder(payload)}catch{order=saveDemoOrder(payload)}
    setDone(order); clearCart();
  }
  if(done) return <section className="section page"><div className="panel glass center"><div className="success">✓</div><h1>Order Confirmed</h1>
    <p>Thank you, {form.name}. Your order number is <b>{done.orderNumber||done._id}</b>.</p>
    <p>Total: <b>{fmt(done.total)}</b> · Cash on Delivery · Delivery in 3–5 working days.</p>
    <Link className="btn primary" to="/shop">Continue Shopping</Link></div></section>;
  if(!cart.length) return <section className="section page"><div className="panel glass center">Your cart is empty. <Link to="/shop">Shop Now</Link></div></section>;
  return <section className="section page"><h1 className="page-title">Checkout</h1>
  <div className="two-col"><form className="panel glass form" onSubmit={submit}>
    {['name','phone','address','city'].map(f=><label key={f}>{f[0].toUpperCase()+f.slice(1)}
      <input value={form[f]} onChange={e=>setForm({...form,[f]:e.target.value})} placeholder={f==='phone'?'03001234567':''}/></label>)}
    <p><b>Payment:</b> Cash on Delivery</p>{error&&<p className="error">{error}</p>}
    <button className="btn primary block">Place Order</button></form>
  <aside className="panel glass summary"><h3>Order Summary</h3>
    {cart.map(i=><p key={i.key}><span>{i.name} ({i.size}{i.color?', '+i.color:''}) × {i.qty}</span><b>{fmt(i.price*i.qty)}</b></p>)}
    <p><span>Subtotal</span><b>{fmt(subtotal)}</b></p>{t.discount>0&&<p><span>Discount</span><b>−{fmt(t.discount)}</b></p>}
    <p><span>Delivery</span><b>{t.delivery===0?'FREE':fmt(t.delivery)}</b></p>
    <p className="total"><span>Total</span><b>{fmt(t.total)}</b></p></aside></div></section>;
}
