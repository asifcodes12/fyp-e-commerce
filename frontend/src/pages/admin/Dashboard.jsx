// Admin page: stats, 7-day sales graph, low-stock warning, inventory and orders.
// Real orders come from backend when admin is logged in; local demo orders are shown as fallback.
import { useEffect, useState } from 'react';
import { useShop } from '../../context/ShopContext.jsx';
import { fmt } from '../../utils/format.js';
import { getOrders, getLocalOrders, updateOrderStatus } from '../../services/orderService.js';
import AdminNav from './AdminNav.jsx';
export default function Dashboard({view='dashboard'}){
  const {products}=useShop(); const [orders,setOrders]=useState([]);
  useEffect(()=>{getOrders().then(d=>setOrders(Array.isArray(d)?d:getLocalOrders())).catch(()=>setOrders(getLocalOrders()))},[]);
  const revenue=orders.reduce((s,o)=>s+(o.total||0),0);
  const low=products.filter(p=>p.stock<=12);
  const days=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const sales=days.map((d,i)=>({d,v:orders.length?Math.round(revenue/7*(0.7+i*0.1)): [4200,6100,5400,7800,9200,11500,8600][i]}));
  const max=Math.max(...sales.map(s=>s.v),1);
  async function setStatus(o,status){try{await updateOrderStatus(o._id,status)}catch{} setOrders(os=>os.map(x=>x===o?{...x,status}:x))}
  return <section className="section page"><AdminNav/><h1 className="page-title">{view==='products'?'Admin Products':view==='orders'?'Admin Orders':'Admin Panel'}</h1>
  {view==='dashboard'&&<><div className="stats">
    <div className="panel glass"><span>Products</span><b>{products.length}</b><small>11 Men · 6 Women · 5 Perfumes</small></div>
    <div className="panel glass"><span>Orders</span><b>{orders.length}</b><small>Cash on Delivery</small></div>
    <div className="panel glass"><span>Revenue</span><b>{fmt(revenue)}</b><small>From listed orders</small></div>
    <div className="panel glass warn"><span>Low Stock</span><b>{low.length}</b><small>{low.map(p=>p.name).join(', ')||'None'}</small></div>
  </div>
  <div className="panel glass"><h3>Sales — Last 7 Days</h3><div className="chart">
    {sales.map(s=><div key={s.d} className="bar-wrap"><div className="bar" style={{height:Math.max(8,s.v/max*160)+'px'}} title={fmt(s.v)}></div><span>{s.d}</span><small>{fmt(s.v)}</small></div>)}
  </div><p className="muted">Best seller: Oud Perfume and Black Hoodie.</p></div></>}
  {view!=='orders'&&<div className="panel glass"><h3>Products Inventory</h3><div className="table-wrap"><table className="table">
    <thead><tr><th>Product</th><th>Category</th><th>Price</th><th>Stock</th><th>Status</th></tr></thead>
    <tbody>{products.map(p=><tr key={p.id} className={p.stock<=12?'low-row':''}><td>{p.name}</td><td>{p.category}</td><td>{fmt(p.price)}</td><td>{p.stock}</td><td>{p.stock<=12?'⚠ Low stock':'In stock'}</td></tr>)}</tbody></table></div></div>}
  {view!=='products'&&<div className="panel glass"><h3>Orders</h3>{orders.length?<div className="table-wrap"><table className="table">
    <thead><tr><th>Order</th><th>Customer</th><th>Items</th><th>Total</th><th>Status</th></tr></thead>
    <tbody>{orders.map((o,i)=><tr key={o._id||i}><td>{o.orderNumber||o._id}</td><td>{o.customer?.name}<br/><small>{o.customer?.phone}</small></td>
    <td>{(o.items||[]).map(it=>`${it.name} (${it.size}${it.color?', '+it.color:''}) × ${it.qty}`).join(', ')}</td><td>{fmt(o.total)}</td>
    <td><select value={o.status||'Pending'} onChange={e=>setStatus(o,e.target.value)}>{['Pending','Shipped','Delivered','Cancelled'].map(s=><option key={s}>{s}</option>)}</select></td></tr>)}</tbody></table></div>
    :<p className="muted">No orders yet. Orders placed at checkout will appear here.</p>}</div>}
  </section>;
}
