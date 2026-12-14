// Context: shop state only — products (API with approved-catalog fallback), cart, wishlist, product popup, toast.
import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { PRODUCTS } from '../data/products.js';
import { STORAGE_KEYS } from '../config.js';
import { getProducts } from '../services/productService.js';
import { sizePrice } from '../utils/format.js';
const ShopContext = createContext(null);
const load=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
export function CartProvider({children}){
  const [products,setProducts]=useState(PRODUCTS);
  const [cart,setCart]=useState(()=>load(STORAGE_KEYS.cart,[]));
  const [wishlist,setWishlist]=useState(()=>load(STORAGE_KEYS.wishlist,[]));
  const [selected,setSelected]=useState(null);
  const [toast,setToast]=useState('');
  useEffect(()=>{ getProducts().then(data=>{
    if(Array.isArray(data)&&data.length){
      // Merge live backend stock/price onto approved catalog (keeps local images/colors).
      setProducts(PRODUCTS.map(local=>{
        const live=data.find(d=>(d.name||'').toLowerCase()===local.name.toLowerCase());
        return live?{...local,stock:live.stock??local.stock,price:live.price??local.price,backendId:live._id}:local;
      }));
    }
  }).catch(()=>{}); },[]);
  useEffect(()=>{localStorage.setItem(STORAGE_KEYS.cart,JSON.stringify(cart))},[cart]);
  useEffect(()=>{localStorage.setItem(STORAGE_KEYS.wishlist,JSON.stringify(wishlist))},[wishlist]);
  const showToast=(m)=>{setToast(m); setTimeout(()=>setToast(''),2400)};
  const openProduct=(p)=>setSelected(typeof p==='object'?p:products.find(x=>x.id===p));
  const toggleWish=(id)=>{setWishlist(w=>w.includes(id)?w.filter(x=>x!==id):[...w,id]); showToast(wishlist.includes(id)?'Removed from wishlist':'Saved to wishlist')};
  function addToCart(product,size,color,qty){
    const price=sizePrice(product,size);
    const key=`${product.id}-${size}-${color||''}`;
    setCart(prev=>{
      const found=prev.find(i=>i.key===key);
      const capped=Math.min(product.stock,(found?.qty||0)+qty);
      if(found) return prev.map(i=>i.key===key?{...i,qty:capped,price}:i);
      return [...prev,{key,productId:product.id,backendId:product.backendId,name:product.name,price,size,color:color||'',qty:Math.min(qty,product.stock),stock:product.stock,image:(product.colors?.find(c=>c.name===color)?.image)||product.image}];
    });
    showToast('Added to cart');
  }
  const setQty=(key,qty)=>setCart(prev=>prev.map(i=>i.key===key?{...i,qty:Math.max(1,Math.min(i.stock||99,qty))}:i));
  const removeItem=(key)=>setCart(prev=>prev.filter(i=>i.key!==key));
  const clearCart=()=>setCart([]);
  const subtotal=useMemo(()=>cart.reduce((s,i)=>s+i.price*i.qty,0),[cart]);
  const count=cart.reduce((s,i)=>s+i.qty,0);
  return <ShopContext.Provider value={{products,cart,wishlist,selected,setSelected,openProduct,toggleWish,addToCart,setQty,removeItem,clearCart,subtotal,count,toast,showToast}}>{children}{toast&&<div className="toast">{toast}</div>}</ShopContext.Provider>;
}
export const useShop=()=>useContext(ShopContext);
// Backwards-compatible cart hook name used by older modules.
export const useCart=useShop;
