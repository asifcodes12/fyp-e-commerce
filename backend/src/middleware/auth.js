// Middleware: request ke beech mein pehchan check karna.
// protect = login zaroori, adminOnly = sirf admin, optionalAuth = guest bhi chalega.
const userRepository = require('../repositories/userRepository');
const { verifyToken } = require('../utils/token');
async function userFromHeader(req) {
  const header = req.headers.authorization || '';
  if (!header.startsWith('Bearer ')) return null;
  const decoded = verifyToken(header.split(' ')[1]);
  return userRepository.findById(decoded.id);
}
const protect = async (req, res, next) => {
  try {
    req.user = await userFromHeader(req);
    if (!req.user) return res.status(401).json({ message: 'Please log in to continue.' });
    next();
  } catch { return res.status(401).json({ message: 'Your session is invalid or has expired. Please log in again.' }); }
};
const adminOnly = (req, res, next) => {
  if (req.user?.role !== 'admin') return res.status(403).json({ message: 'Admin access only.' });
  next();
};
const optionalAuth = async (req, res, next) => {
  try { req.user = await userFromHeader(req); } catch { req.user = null; }
  next();
};
module.exports = { protect, adminOnly, optionalAuth };
