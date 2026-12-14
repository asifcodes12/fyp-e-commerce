
// Seed: 17 products + admin user database mein daalna (ek dafa chalana hai).
const env = require('./src/config/env');
const connectDB = require('./src/config/db');
const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
const productRepository = require('./src/repositories/productRepository');
const userRepository = require('./src/repositories/userRepository');
const products = require('./data/products.json');
(async () => {
  await connectDB();
  await productRepository.deleteAll();
  await productRepository.insertMany(products.map(({ id, ...rest }) => rest));
  console.log(`${products.length} products seeded successfully.`);
  // Admin user (pehle se ho to dobara nahi banega)
  const adminEmail = env.adminEmail;
  if (!(await userRepository.findByEmail(adminEmail))) {
    await userRepository.create({ name: 'Admin', email: adminEmail, role: 'admin',
      password: await bcrypt.hash(process.env.ADMIN_PASSWORD || 'admin123', 10) });
    console.log(`Admin created: ${adminEmail} / ${process.env.ADMIN_PASSWORD || 'admin123'}  (please change this password)`);
  }
  await mongoose.disconnect();
})();
