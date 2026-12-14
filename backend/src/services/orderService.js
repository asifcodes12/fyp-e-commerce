// Service: order business rules — server-side price check, coupon/delivery, stock decrease.
const orderRepository = require('../repositories/orderRepository');
const productRepository = require('../repositories/productRepository');
const AppError = require('../utils/AppError');
function sizePrice(product,size){return product.category==='Perfumes'&&size==='100ml'?product.price+1500:product.price}
async function createOrder(user,{customer,items,coupon,paymentMethod}){
  if(!customer?.name||!/^03\d{9}$/.test(String(customer.phone||'').replace(/[\s-]/g,''))||!customer.address||!customer.city)
    throw new AppError('Please fill name, valid Pakistani mobile number, address and city.',400);
  if(!items?.length) throw new AppError('Order items are required.',400);
  const lines=[]; let subtotal=0;
  for(const item of items){
    let product=null;
    try{ product=item.productId&&String(item.productId).length===24?await productRepository.findById(item.productId):null; }catch{ product=null; }
    if(!product) product=await productRepository.findByName(item.name);
    if(!product) throw new AppError(`Product not found: ${item.name}`,400);
    const qty=Math.max(1,Number(item.qty)||1);
    if(product.stock<qty) throw new AppError(`Only ${product.stock} in stock for ${product.name}.`,400);
    const price=sizePrice(product,item.size);
    subtotal+=price*qty;
    lines.push({product,line:{productId:String(product._id),name:product.name,price,size:item.size,color:item.color||'',qty}});
  }
  const discount=String(coupon||'').toUpperCase()==='BUTT10'?Math.round(subtotal*0.10):0;
  const delivery=subtotal-discount>=5000?0:250;
  const total=subtotal-discount+delivery;
  for(const {product,line} of lines){
    const updated=await productRepository.decreaseStock(product._id,line.qty);
    if(!updated) throw new AppError(`Only ${product.stock} in stock for ${product.name}.`,400);
  }
  const orderNumber='BO-'+Date.now().toString().slice(-6);
  return orderRepository.create({orderNumber,user:user?._id,customer,items:lines.map(x=>x.line),subtotal,discount,delivery,coupon:discount?'BUTT10':'',total,paymentMethod:paymentMethod||'Cash on Delivery'});
}
const myOrders=(user)=>orderRepository.findByUser(user._id);
const allOrders=()=>orderRepository.findAll();
async function updateOrderStatus(id,status){
  if(!['Pending','Shipped','Delivered','Cancelled'].includes(status)) throw new AppError('Invalid order status.',400);
  const order=await orderRepository.updateStatus(id,status);
  if(!order) throw new AppError('Order not found.',404);
  return order;
}
module.exports={createOrder,myOrders,allOrders,updateOrderStatus,sizePrice};
