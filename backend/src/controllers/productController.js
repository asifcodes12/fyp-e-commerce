// Controller: sirf request/response. Asli kaam productService karta hai.
const productService = require('../services/productService');
const asyncHandler = require('../utils/asyncHandler');
module.exports = {
  list: asyncHandler(async (req, res) => res.json(await productService.listProducts(req.query))),
  getOne: asyncHandler(async (req, res) => res.json(await productService.getProduct(req.params.id))),
  create: asyncHandler(async (req, res) => res.status(201).json(await productService.createProduct(req.body))),
  update: asyncHandler(async (req, res) => res.json(await productService.updateProduct(req.params.id, req.body))),
  remove: asyncHandler(async (req, res) => res.json(await productService.deleteProduct(req.params.id))),
};
