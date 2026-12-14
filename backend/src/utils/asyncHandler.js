// Util: async controller ki ghalti khud errorHandler tak bhejta hai,
// taake har controller mein try/catch na likhna pare.
module.exports = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
