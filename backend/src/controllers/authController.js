// Controller: sirf request lena, service ko dena, response bhejna. Business rule yahan nahi.
const authService = require('../services/authService');
const asyncHandler = require('../utils/asyncHandler');
const register = asyncHandler(async (req, res) => res.status(201).json(await authService.register(req.body)));
const login = asyncHandler(async (req, res) => res.json(await authService.login(req.body)));
module.exports = { register, login };
