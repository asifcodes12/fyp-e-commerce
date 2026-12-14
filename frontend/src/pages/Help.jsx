// Page: Help pages — Delivery, Returns, Size Guide, FAQs, Contact (English only).
import { useState } from 'react';
const CONTENT={
 delivery:{title:'Delivery Information',body:['We deliver across Pakistan within 3–5 working days.','Delivery is free on orders over PKR 5,000. Orders under PKR 5,000 have a delivery charge of PKR 250.','Payment is Cash on Delivery — you pay when your order arrives.','After checkout, your order number is shown on the screen. Please save it.']},
 returns:{title:'Returns & Exchange',body:['You can exchange an item within 7 days if the size is wrong or the product is damaged, as long as it is unused.','For size exchanges, the customer covers the delivery charges.','Perfumes can only be exchanged if the bottle arrives damaged or leaking.']},
 contact:{title:'Contact',body:['Butt Outfits, Lahore, Pakistan.','Open Monday to Saturday, 9am–9pm.','For product, price or delivery questions, use the chat assistant on this website.','Delivery in 3–5 working days. Free delivery on orders over PKR 5,000.']},
};
export default function Help({page}){
  const [open,setOpen]=useState(0);
  if(page==='size-guide') return <section className="section page narrow"><h1 className="page-title">Size Guide</h1>
    <div className="panel glass"><table className="table"><thead><tr><th>Size</th><th>Chest (inches)</th><th>Waist (inches)</th></tr></thead>
    <tbody>{[['S','36–38','28–30'],['M','38–40','30–32'],['L','40–42','32–34'],['XL','42–44','34–36']].map(r=><tr key={r[0]}>{r.map(c=><td key={c}>{c}</td>)}</tr>)}</tbody></table>
    <p>Jeans and Trouser sizes are waist sizes: 30, 32, 34, 36. Perfumes come in 50ml and 100ml bottles. Shawl is One Size.</p></div></section>;
  if(page==='faqs'){const faqs=[['How long does delivery take?','3–5 working days across Pakistan.'],['Is delivery free?','Free on orders over PKR 5,000; otherwise PKR 250.'],['How do I pay?','Cash on Delivery.'],['Can I exchange a size?','Yes, within 7 days if unused. Customer covers exchange delivery charges.'],['Does coupon BUTT10 work?','Yes, BUTT10 gives 10% off in the cart.'],['How do I choose a colour?','Tap any product, then tap a colour inside the popup — the photo changes instantly.']];
    return <section className="section page narrow"><h1 className="page-title">FAQs</h1>{faqs.map(([q,a],i)=>
    <div key={q} className="panel glass faq"><button onClick={()=>setOpen(open===i?-1:i)}>{q}<span>{open===i?'−':'+'}</span></button>{open===i&&<p>{a}</p>}</div>)}</section>;}
  const c=CONTENT[page]||CONTENT.contact;
  return <section className="section page narrow"><h1 className="page-title">{c.title}</h1><div className="panel glass">{c.body.map(p=><p key={p}>{p}</p>)}</div></section>;
}
