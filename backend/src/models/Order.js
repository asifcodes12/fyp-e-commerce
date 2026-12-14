// Model: Order data shape only.
const mongoose = require('mongoose');
const orderSchema = new mongoose.Schema({
  orderNumber:{type:String,unique:true},
  user:{type:mongoose.Schema.Types.ObjectId,ref:'User'},
  customer:{name:{type:String,required:true},phone:{type:String,required:true},address:{type:String,required:true},city:{type:String,required:true}},
  items:[{productId:String,name:String,price:Number,size:String,color:String,qty:Number}],
  subtotal:Number,discount:{type:Number,default:0},delivery:{type:Number,default:0},coupon:{type:String,default:''},
  total:{type:Number,required:true},paymentMethod:{type:String,default:'Cash on Delivery'},
  status:{type:String,enum:['Pending','Shipped','Delivered','Cancelled'],default:'Pending'},
},{timestamps:true});
module.exports = mongoose.model('Order', orderSchema);
