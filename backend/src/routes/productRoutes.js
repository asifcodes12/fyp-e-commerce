// Routes: sirf URL -> controller mapping, saath mein admin guard.
const router = require('express').Router();
const productController = require('../controllers/productController');
const { protect, adminOnly } = require('../middleware/auth');
// GET /api/products?category=Perfumes&search=oud
router.get('/', productController.list);
router.get('/:id', productController.getOne);
router.post('/', protect, adminOnly, productController.create);
router.put('/:id', protect, adminOnly, productController.update);
router.delete('/:id', protect, adminOnly, productController.remove);
module.exports = router;
