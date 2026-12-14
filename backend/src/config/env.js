// Config: saari environment settings ek jagah. Baaki code process.env seedha nahi parhta.
const path = require('path');
require('dotenv').config({ path: path.join(__dirname, '..', '..', '.env') });
module.exports = {
  port: process.env.PORT || 5000,
  mongoUri: process.env.MONGO_URI || 'mongodb://127.0.0.1:27017/butt-outfits',
  jwtSecret: process.env.JWT_SECRET || 'dev-secret-change-me',
  adminEmail: process.env.ADMIN_EMAIL || 'admin@buttoutfits.pk',
  corsOrigin: process.env.CORS_ORIGIN || '*',
  adminPassword: process.env.ADMIN_PASSWORD || 'admin123',
};
