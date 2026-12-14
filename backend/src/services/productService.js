// Service: products ke business rules (filter banana, na mile to error).
const productRepository = require('../repositories/productRepository');
const AppError = require('../utils/AppError');
async function listProducts({ category, search } = {}) {
  const filter = {};
  if (category) filter.category = category;
  if (search) filter.name = { $regex: search, $options: 'i' };
  return productRepository.findAll(filter);
}
async function getProduct(id) {
  let product = null;
  try { product = await productRepository.findById(id); } catch { product = null; }
  if (!product) throw new AppError('Product not found.', 404);
  return product;
}
const createProduct = (data) => productRepository.create(data);
async function updateProduct(id, data) {
  const product = await productRepository.update(id, data);
  if (!product) throw new AppError('Product not found.', 404);
  return product;
}
async function deleteProduct(id) {
  await productRepository.remove(id);
  return { message: 'Product deleted successfully.' };
}
module.exports = { listProducts, getProduct, createProduct, updateProduct, deleteProduct };
