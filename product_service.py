import sqlite3
import json
from monitor import log_event

# ============================================================================
# PRODUCT SERVICE - Optimized SQLite Queries (Lazy Loading)
# ============================================================================

DATABASE = 'products.db'

class ProductService:
    """Efficient product search using SQLite."""
    
    def __init__(self):
        self.db = DATABASE
        self._create_indexes()
    
    def _create_indexes(self):
        """Create indexes for faster queries."""
        try:
            conn = sqlite3.connect(self.db)
            cursor = conn.cursor()
            # Create indexes on commonly searched columns
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON products(category_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_price ON products(price)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_rating ON products(rating)')
            conn.commit()
            conn.close()
        except Exception as e:
            log_event('product_service', 'error', {'error': str(e)})
    
    def search_by_category(self, category_name, limit=10):
        """Search products by category (lazy loading - only fetch what's needed)."""
        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = sqlite3.Row  # Return rows as dictionaries
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT p.* FROM products p
                JOIN categories c ON p.category_id = c.id
                WHERE c.name = ? AND p.in_stock = 1
                ORDER BY p.rating DESC
                LIMIT ?
            ''', (category_name, limit))
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            # Parse JSON specs
            for product in results:
                if product['specs']:
                    product['specs'] = json.loads(product['specs'])
            
            return results
        except Exception as e:
            log_event('product_service', 'error', {'error': str(e)})
            return []
    
    def search_by_price(self, min_price=0, max_price=10000, limit=10):
        """Search products by price range."""
        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM products
                WHERE price BETWEEN ? AND ? AND in_stock = 1
                ORDER BY price ASC, rating DESC
                LIMIT ?
            ''', (min_price, max_price, limit))
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            for product in results:
                if product['specs']:
                    product['specs'] = json.loads(product['specs'])
            
            return results
        except Exception as e:
            log_event('product_service', 'error', {'error': str(e)})
            return []
    
    def search_by_name(self, search_term, limit=10):
        """Full-text search by product name or brand."""
        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            search = f"%{search_term}%"
            cursor.execute('''
                SELECT * FROM products
                WHERE (name LIKE ? OR brand LIKE ?) AND in_stock = 1
                ORDER BY rating DESC
                LIMIT ?
            ''', (search, search, limit))
            
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            for product in results:
                if product['specs']:
                    product['specs'] = json.loads(product['specs'])
            
            return results
        except Exception as e:
            log_event('product_service', 'error', {'error': str(e)})
            return []
    
    def get_product_by_id(self, product_id):
        """Get single product details (minimal query)."""
        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                product = dict(result)
                if product['specs']:
                    product['specs'] = json.loads(product['specs'])
                return product
            return None
        except Exception as e:
            log_event('product_service', 'error', {'error': str(e)})
            return None
    
    def get_categories(self):
        """Get all categories (lightweight query)."""
        try:
            conn = sqlite3.connect(self.db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT id, name, description FROM categories')
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
            
            return results
        except Exception as e:
            log_event('product_service', 'error', {'error': str(e)})
            return []
    
    def format_products(self, products, product_type='generic'):
        """Format search results for display."""
        if not products:
            return "We don't have products matching those criteria. Would you like to try a different search?"
        
        result = f"Great! I found {len(products)} product(s):\n\n"
        
        for i, product in enumerate(products[:5], 1):  # Show top 5
            specs = product.get('specs', {}) or {}
            
            result += f"{i}. **{product['name']}** by {product['brand']}\n"
            result += f"   Price: R{product['price']:.2f} | Rating: {product.get('rating', 'N/A')}\n"
            
            # Add key specs
            if specs:
                spec_str = ' | '.join([f"{k}: {v}" for k, v in list(specs.items())[:3]])
                result += f"   Specs: {spec_str}\n"
            
            result += f"   Stock: {'✓ In Stock' if product.get('in_stock') else '✗ Out of Stock'}\n\n"
        
        result += "Would you like more details on any of these products?"
        return result
    
    def format_product_details(self, product):
        """Format detailed product information."""
        if not product:
            return "Product not found."
        
        specs = product.get('specs', {}) or {}
        
        details = f"**{product['name']}**\n"
        details += f"Brand: {product['brand']}\n"
        details += f"Price: R{product['price']:.2f}\n"
        details += f"Rating: {product.get('rating', 'N/A')}\n"
        details += f"Status: {'In Stock ✓' if product.get('in_stock') else 'Out of Stock ✗'}\n\n"
        
        if product['description']:
            details += f"Description: {product['description']}\n\n"
        
        if specs:
            details += "Specifications:\n"
            for key, value in specs.items():
                details += f"• {key.replace('_', ' ').title()}: {value}\n"
        
        details += "\nWould you like to add this to your cart or get more information?"
        return details

# Global instance
product_service = ProductService()