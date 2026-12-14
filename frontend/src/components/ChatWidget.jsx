// Component: chat window only; answers come from Python RAG service, with English fallback.
import { useState } from 'react';
import { sendChatMessage } from '../services/chatService.js';
import { useShop } from '../context/ShopContext.jsx';
import { fmt, searchProducts } from '../utils/format.js';
export default function ChatWidget(){
  const {products}=useShop(); const [open,setOpen]=useState(false); const [input,setInput]=useState('');
  const [msgs,setMsgs]=useState([{from:'bot',text:'Hello! Ask me about products, prices, sizes or delivery.'}]);
  async function send(text=input){ if(!text.trim())return; setMsgs(m=>[...m,{from:'user',text}]); setInput('');
    try{ const answer=await sendChatMessage(text); setMsgs(m=>[...m,{from:'bot',text:answer}]); }
    catch{
      const low=text.toLowerCase().trim(); let answer;
      if(/^(hi|hello|hey|salam|assalamualaikum|assalam o alaikum|aoa)[!. ]*$/.test(low)) answer='Hello! Welcome to Butt Outfits. Ask me about products, prices, sizes, colours or delivery.';
      else if(/^(thanks|thank you|shukriya|meherbani)[!. ]*$/.test(low)) answer='You are welcome! If you need help with a product, price, size or delivery, just ask.';
      else if(/^(bye|goodbye|allah hafiz|khuda hafiz)[!. ]*$/.test(low)) answer='Goodbye! Thank you for visiting Butt Outfits.';
      else if(/^(help|madad|menu|options)[!. ]*$/.test(low)) answer='I can help with product availability, prices, sizes, colours, delivery, returns, payment and coupon BUTT10. For example, ask: Black hoodie price?';
      else if(/delivery|deliver|shipping/.test(low)) answer='We deliver across Pakistan within 3–5 working days. Delivery is free on orders over PKR 5,000; otherwise it is PKR 250.';
      else { const hits=searchProducts(products,text.replace(/kaala|kala/gi,'black').replace(/khushbu/gi,'perfume'));
        answer=hits.length?hits.slice(0,3).map(p=>`${p.name} — ${fmt(p.price)} (stock ${p.stock}, sizes: ${p.sizes.join(', ')})`).join('\n')
        :"Sorry, we don't carry that product. Butt Outfits only sells clothing for men and women, and perfumes."; }
      setMsgs(m=>[...m,{from:'bot',text:answer}]);
    } }
  return <><button className="chat-fab glass-strong" onClick={()=>setOpen(!open)}>{open?'×':'💬 Chat'}</button>
  {open&&<div className="chat glass-strong"><div className="chat-head">Butt Outfits Assistant</div>
    <div className="chat-body">{msgs.map((m,i)=><div key={i} className={'msg '+m.from}>{m.text}</div>)}</div>
    <div className="chat-quick">{['Black hoodie price?','Delivery time?','Perfumes under 5000'].map(q=><button key={q} onClick={()=>send(q)}>{q}</button>)}</div>
    <form className="chat-form" onSubmit={e=>{e.preventDefault();send()}}><input value={input} onChange={e=>setInput(e.target.value)} placeholder="Type your question..."/><button>Send</button></form>
  </div>}</>;
}
