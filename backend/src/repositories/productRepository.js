// Repository: sirf database se Product lena/ banana/ badalna/ hatana.
const Product = require('../models/Product');
module.exports = {
  findAll: (filter = {}) => Product.find(filter).sort({ createdAt: -1 }),
  findById: (id) => Product.findById(id),
  create: (data) => Product.create(data),
  update: (id, data) => Product.findByIdAndUpdate(id, data, { new: true, runValidators: true }),
  remove: (id) => Product.findByIdAndDelete(id),
  deleteAll: () => Product.deleteMany({}),
  insertMany: (items) => Product.insertMany(items),
  findByName: (name) => Product.findOne({ name }),
  decreaseStock: (id, qty) => Product.findOneAndUpdate({ _id:id, stock:{ $gte:qty } }, { $inc:{ stock:-qty } }, { new:true }),
};
