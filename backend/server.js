// Server: sirf database jorna aur port par sunna shuru karna.
const env = require('./src/config/env');
const connectDB = require('./src/config/db');
const createApp = require('./src/app');
connectDB()
  .then(() => createApp().listen(env.port, () => console.log(`Backend: http://localhost:${env.port}`)))
  .catch((e) => { console.error('Could not connect to MongoDB:', e.message); process.exit(1); });
