// Config: brand and service addresses in one place.
export const BRAND_NAME = 'Butt Outfits';
export const BRAND_TAGLINE = 'Clothes & Perfumes';
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';
export const RAG_URL = import.meta.env.VITE_RAG_URL || 'http://localhost:8001';
export const STORAGE_KEYS = { token:'bo_token', user:'bo_user', cart:'bo_cart', wishlist:'bo_wishlist', orders:'bo_orders' };
