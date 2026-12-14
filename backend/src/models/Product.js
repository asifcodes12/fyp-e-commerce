// Model: Product data shape only. Business logic lives in services.
const mongoose = require('mongoose');
const colorSchema = new mongoose.Schema({ name:String, hex:String, image:String }, { _id:false });
const productSchema = new mongoose.Schema({
  name:{type:String,required:true,trim:true},
  category:{type:String,required:true,enum:['Men Clothes','Women Clothes','Perfumes']},
  price:{type:Number,required:true,min:0},
  sizes:[String], stock:{type:Number,default:0,min:0},
  description:{type:String,default:''}, image:{type:String,default:''}, alt:{type:String,default:''},
  colors:[colorSchema], rating:{type:Number,default:4.5}, reviewsCount:{type:Number,default:0},
  featured:{type:Boolean,default:false}, isNew:{type:Boolean,default:false}, bestSeller:{type:Boolean,default:false},
},{timestamps:true,suppressReservedKeysWarning:true});
module.exports = mongoose.model('Product', productSchema);
