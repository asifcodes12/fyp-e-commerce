// Service: register/login ke business rules. Request/response yahan nahi aata,
// is liye ye logic controller ke baghair bhi test ho sakti hai.
const bcrypt = require('bcryptjs');
const userRepository = require('../repositories/userRepository');
const AppError = require('../utils/AppError');
const { signToken } = require('../utils/token');
const publicUser = (u) => ({ id: u._id, name: u.name, email: u.email, role: u.role });
async function register({ name, email, password }) {
  if (!name || !email || !password) throw new AppError('Name, email and password are required.', 400);
  if (await userRepository.findByEmail(email)) throw new AppError('This email is already registered.', 400);
  const user = await userRepository.create({ name, email, password: await bcrypt.hash(password, 10) });
  return { token: signToken(user), user: publicUser(user) };
}
async function login({ email, password }) {
  const user = await userRepository.findByEmail(email);
  if (!user || !(await bcrypt.compare(password || '', user.password)))
    throw new AppError('Incorrect email or password.', 401);
  return { token: signToken(user), user: publicUser(user) };
}
module.exports = { register, login, publicUser };
