// Util: sirf JWT token banana. Login ka faisla authService karta hai.
const jwt = require('jsonwebtoken');
const env = require('../config/env');
const signToken = (user) => jwt.sign({ id: user._id, role: user.role }, env.jwtSecret, { expiresIn: '7d' });
const verifyToken = (token) => jwt.verify(token, env.jwtSecret);
module.exports = { signToken, verifyToken };
