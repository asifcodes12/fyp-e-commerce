// App: Express app banana (middleware + routes jorna). Server chalana server.js ka kaam hai,
// taake app ko test mein baghair port khole use kiya ja sake.
const express = require('express');
const cors = require('cors');
const authRoutes = require('./routes/authRoutes');
const productRoutes = require('./routes/productRoutes');
const orderRoutes = require('./routes/orderRoutes');
const { notFound, errorHandler } = require('./middleware/errorHandler');
function createApp() {
  const app = express();
  app.use(cors({ origin: require('./config/env').corsOrigin }));
  app.use(express.json());
  app.get('/health', (req, res) => res.json({ status: 'ok', service: 'butt-outfits-backend' }));
  app.use('/api/auth', authRoutes);
  app.use('/api/products', productRoutes);
  app.use('/api/orders', orderRoutes);
  app.use(notFound);
  app.use(errorHandler);
  return app;
}
module.exports = createApp;
