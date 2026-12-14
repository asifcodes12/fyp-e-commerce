// Util: business error jisme HTTP status bhi ho. Services ye throw karti hain,
// errorHandler middleware isay response mein badalta hai.
class AppError extends Error {
  constructor(message, statusCode = 400) { super(message); this.statusCode = statusCode; }
}
module.exports = AppError;
