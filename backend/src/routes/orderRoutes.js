// Routes: sirf URL -> controller mapping, saath mein login/admin guard.
const router = require('express').Router();
const orderController = require('../controllers/orderController');
const { protect, adminOnly, optionalAuth } = require('../middleware/auth');
router.post('/', optionalAuth, orderController.create); // guest bhi order kar sakta hai
router.get('/mine', protect, orderController.mine);
router.get('/', protect, adminOnly, orderController.list);
router.put('/:id/status', protect, adminOnly, orderController.updateStatus);
module.exports = router;
