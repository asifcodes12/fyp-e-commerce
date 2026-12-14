// Controller: sirf request/response. Asli kaam orderService karta hai.
const orderService = require('../services/orderService');
const asyncHandler = require('../utils/asyncHandler');
module.exports = {
  create: asyncHandler(async (req, res) => res.status(201).json(await orderService.createOrder(req.user, req.body))),
  mine: asyncHandler(async (req, res) => res.json(await orderService.myOrders(req.user))),
  list: asyncHandler(async (req, res) => res.json(await orderService.allOrders())),
  updateStatus: asyncHandler(async (req, res) => res.json(await orderService.updateOrderStatus(req.params.id, req.body.status))),
};
