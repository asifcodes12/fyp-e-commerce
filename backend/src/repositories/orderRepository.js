// Repository: sirf database se Order lena/ banana/ status badalna.
const Order = require('../models/Order');
module.exports = {
  create: (data) => Order.create(data),
  findByUser: (userId) => Order.find({ user: userId }).sort({ createdAt: -1 }),
  findAll: () => Order.find().sort({ createdAt: -1 }),
  updateStatus: (id, status) => Order.findByIdAndUpdate(id, { status }, { new: true }),
};
