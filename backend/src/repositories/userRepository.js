// Repository: sirf database se User lena/ banana. Koi business rule yahan nahi.
const User = require('../models/User');
module.exports = {
  findByEmail: (email) => User.findOne({ email }),
  findById: (id) => User.findById(id).select('-password'),
  create: (data) => User.create(data),
};
