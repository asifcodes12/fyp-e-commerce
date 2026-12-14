// Routes: sirf ye batana ke konsi URL par konsa controller chalega. Logic yahan nahi.
const router = require('express').Router();
const authController = require('../controllers/authController');
router.post('/register', authController.register);
router.post('/login', authController.login);
module.exports = router;
