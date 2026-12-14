// Component: professional store footer.
import { Link } from 'react-router-dom';
export default function Footer(){return <footer className="footer glass">
  <div className="footer-grid">
    <div><div className="logo"><span className="logo-mark">B</span><span>Butt Outfits<small>Clothes & Perfumes</small></span></div>
      <p>Simple, comfortable clothing and long-lasting perfumes for everyday wear. Cash on Delivery across Pakistan.</p></div>
    <div><h4>Shop</h4><Link to="/men">Men Clothes</Link><Link to="/women">Women Clothes</Link><Link to="/perfumes">Perfumes</Link><Link to="/sale">Sale</Link></div>
    <div><h4>Help</h4><Link to="/delivery">Delivery Information</Link><Link to="/returns">Returns & Exchange</Link><Link to="/size-guide">Size Guide</Link><Link to="/faqs">FAQs</Link><Link to="/contact">Contact</Link></div>
    <div><h4>Contact</h4><p>Lahore, Pakistan</p><p>Mon–Sat, 9am–9pm</p><p>Delivery in 3–5 working days</p><p>Free delivery over PKR 5,000</p></div>
  </div><div className="copy">© {new Date().getFullYear()} Butt Outfits. All rights reserved.</div></footer>}
