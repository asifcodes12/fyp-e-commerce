// App: routes only. Pages/components/context each have one job (SOLID).
import { useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar.jsx';
import Footer from './components/Footer.jsx';
import ChatWidget from './components/ChatWidget.jsx';
import ProductModal from './components/ProductModal.jsx';
import Home from './pages/Home.jsx';
import Shop from './pages/Shop.jsx';
import Wishlist from './pages/Wishlist.jsx';
import Cart from './pages/Cart.jsx';
import Checkout from './pages/Checkout.jsx';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import Help from './pages/Help.jsx';
import ProductDetail from './pages/ProductDetail.jsx';
import Dashboard from './pages/admin/Dashboard.jsx';
import AdminProducts from './pages/admin/AdminProducts.jsx';
import AdminOrders from './pages/admin/AdminOrders.jsx';
import { useAuth } from './hooks/useAuth.js';
function AdminGuard({children}){const {isAdmin}=useAuth();return isAdmin?children:<Navigate to="/login" replace/>}
export default function App(){
  useEffect(()=>{document.title='Butt Outfits — Clothes & Perfumes';
    const els=document.querySelectorAll('.reveal');
    const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)e.target.classList.add('in')}),{threshold:.08});
    els.forEach(el=>io.observe(el)); return ()=>io.disconnect();},[]);
  return <><Navbar/><main>
    <Routes>
      <Route path="/" element={<Home/>}/>
      <Route path="/shop" element={<Shop category="All"/>}/>
      <Route path="/men" element={<Shop category="Men Clothes"/>}/>
      <Route path="/women" element={<Shop category="Women Clothes"/>}/>
      <Route path="/perfumes" element={<Shop category="Perfumes"/>}/>
      <Route path="/sale" element={<Shop category="Sale"/>}/>
      <Route path="/product/:id" element={<ProductDetail/>}/>
      <Route path="/wishlist" element={<Wishlist/>}/>
      <Route path="/cart" element={<Cart/>}/>
      <Route path="/checkout" element={<Checkout/>}/>
      <Route path="/login" element={<Login/>}/>
      <Route path="/register" element={<Register/>}/>
      <Route path="/delivery" element={<Help page="delivery"/>}/>
      <Route path="/returns" element={<Help page="returns"/>}/>
      <Route path="/size-guide" element={<Help page="size-guide"/>}/>
      <Route path="/faqs" element={<Help page="faqs"/>}/>
      <Route path="/contact" element={<Help page="contact"/>}/>
      <Route path="/admin" element={<AdminGuard><Dashboard/></AdminGuard>}/>
      <Route path="/admin/products" element={<AdminGuard><AdminProducts/></AdminGuard>}/>
      <Route path="/admin/orders" element={<AdminGuard><AdminOrders/></AdminGuard>}/>
      <Route path="*" element={<Navigate to="/" replace/>}/>
    </Routes></main><Footer/><ProductModal/><ChatWidget/></>;
}
