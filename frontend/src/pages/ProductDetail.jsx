// Page: direct product link opens the same popup used across the store.
import { useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useShop } from '../context/ShopContext.jsx';
export default function ProductDetail(){const {id}=useParams();const {products,openProduct}=useShop();
useEffect(()=>{const p=products.find(x=>x.id===Number(id));if(p)openProduct(p)},[id,products]);
return <section className="section page center"><p>Opening product…</p><Link className="btn primary" to="/shop">Back to Shop</Link></section>}
