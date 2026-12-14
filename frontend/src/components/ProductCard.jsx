// Component: product card only — photo/name/price/stars/wishlist. Click opens popup.
import { useShop } from '../context/ShopContext.jsx';
import { fmt, stars } from '../utils/format.js';
export default function ProductCard({product}){
  const {openProduct,wishlist,toggleWish}=useShop();
  const wished=wishlist.includes(product.id);
  const old=Math.round(product.price/0.8/100)*100;
  return <article className="pcard glass" onClick={()=>openProduct(product)}>
    <div className="pimg"><img src={product.image} alt={product.alt||product.name} loading="lazy"/>
      {product.price<5000&&<span className="badge">Sale</span>}
      {product.isNew&&<span className="badge new">New</span>}
      <button className="heart" aria-label="Wishlist" onClick={(e)=>{e.stopPropagation();toggleWish(product.id)}}>{wished?'♥':'♡'}</button>
    </div>
    <div className="pbody"><small className="pcat">{product.category}</small><h3>{product.name}</h3>
      <div className="stars">{stars(product.rating)} <small>{product.rating} ({product.reviewsCount} reviews)</small></div>
      <div className="price">{fmt(product.price)} {product.price<5000&&<><s>{fmt(old)}</s><span className="off">20% OFF</span></>}</div>
      {product.stock<=12&&<div className="low">Only {product.stock} left</div>}
      <button className="btn primary card-add" onClick={(e)=>{e.stopPropagation();openProduct(product)}}>Add to Cart</button>
    </div></article>;
}
