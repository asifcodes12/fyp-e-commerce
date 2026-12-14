// Config: sirf MongoDB connection ki zimmedari.
const mongoose = require('mongoose');
const env = require('./env');
async function connectDB(uri = env.mongoUri) {
  await mongoose.connect(uri);
  console.log('MongoDB connected');
  return mongoose.connection;
}
module.exports = connectDB;
