import { useShop } from '../context/ShopContext.jsx';
import ProductCard from '../components/ProductCard.jsx';
export default function Wishlist(){const {products,wishlist}=useShop();const items=products.filter(p=>wishlist.includes(p.id));
return <section className="section page"><h1 className="page-title">Wishlist</h1><p className="muted">Your saved products.</p>
{items.length?<div className="grid">{items.map(p=><ProductCard key={p.id} product={p}/>)}</div>:<div className="panel glass center">Your wishlist is empty. Tap the heart on any product to save it here.</div>}</section>}
