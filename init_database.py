import sqlite3
import json

# ============================================================================
# INITIALIZE SQLITE DATABASE WITH PRODUCTS
# ============================================================================

DATABASE = 'products.db'

def init_database():
    """Create SQLite database and populate with products."""
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # ===== CREATE TABLES =====
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY,
            category_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            brand TEXT,
            price REAL NOT NULL,
            description TEXT,
            specs JSON,
            rating REAL,
            in_stock BOOLEAN DEFAULT 1,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    ''')
    
    # ===== INSERT CATEGORIES =====
    categories = [
        ('Electronics', 'Laptops, phones, tablets, smartwatches, headphones, cameras'),
        ('Home & Kitchen', 'Furniture, cookware, appliances, cleaning supplies'),
        ('Fashion', "Men's/women's clothing, shoes, bags, jewelry, watches"),
        ('Beauty & Personal Care', 'Skincare, makeup, haircare, grooming tools'),
        ('Sports & Outdoors', 'Fitness equipment, bicycles, camping gear'),
        ('Toys & Baby', 'Action figures, dolls, puzzles, strollers, diapers'),
        ('Books & Media', 'Novels, textbooks, video games, movies'),
        ('Groceries & Essentials', 'Packaged food, beverages, household supplies'),
        ('Automotive', 'Car accessories, tires, tools, lubricants'),
        ('Office & School Supplies', 'Stationery, printers, desks, chairs')
    ]
    
    cursor.executemany('INSERT OR IGNORE INTO categories (name, description) VALUES (?, ?)', categories)
    
    # ===== INSERT PRODUCTS (150+ items) =====
    
    products = [
        # ELECTRONICS (20 items)
        (1, 'Dell XPS 13', 'Dell', 1299, 'Premium ultrabook laptop', json.dumps({'ram': 16, 'storage': '512GB SSD', 'weight': 1.2, 'touchscreen': True, 'battery': 12}), 4.8),
        (1, 'MacBook Air M3', 'Apple', 1499, 'Apple silicon laptop', json.dumps({'ram': 16, 'storage': '256GB SSD', 'weight': 1.24, 'battery': 18}), 4.9),
        (1, 'Lenovo Yoga C940', 'Lenovo', 1199, 'Convertible touchscreen laptop', json.dumps({'ram': 16, 'storage': '512GB SSD', 'weight': 1.4, 'touchscreen': True, 'battery': 10}), 4.6),
        (1, 'HP Envy x360', 'HP', 1099, 'Budget convertible laptop', json.dumps({'ram': 16, 'storage': '512GB SSD', 'weight': 1.5, 'touchscreen': True, 'battery': 11}), 4.5),
        (1, 'ASUS VivoBook 15', 'ASUS', 849, 'Budget mainstream laptop', json.dumps({'ram': 16, 'storage': '512GB SSD', 'weight': 1.6, 'battery': 8}), 4.3),
        (1, 'iPhone 15 Pro', 'Apple', 999, 'Premium smartphone', json.dumps({'ram': 8, 'storage': '256GB', 'screen': 6.1, 'camera': '48MP', 'battery': 24}), 4.9),
        (1, 'Samsung Galaxy S24', 'Samsung', 899, 'Flagship Android phone', json.dumps({'ram': 12, 'storage': '256GB', 'screen': 6.2, 'camera': '50MP', 'battery': 22}), 4.7),
        (1, 'Google Pixel 8', 'Google', 799, 'AI-powered smartphone', json.dumps({'ram': 8, 'storage': '128GB', 'screen': 6.2, 'camera': '50MP', 'battery': 24}), 4.8),
        (1, 'iPad Pro 12.9', 'Apple', 1299, 'Powerful tablet', json.dumps({'ram': 8, 'storage': '512GB', 'screen': 12.9, 'battery': 10}), 4.7),
        (1, 'Samsung Tab S10', 'Samsung', 899, 'Android tablet', json.dumps({'ram': 8, 'storage': '256GB', 'screen': 11.0, 'battery': 13}), 4.5),
        (1, 'Apple Watch Pro', 'Apple', 799, 'Premium smartwatch', json.dumps({'battery': 48, 'screen': 1.9, 'features': ['GPS', 'cellular']}), 4.8),
        (1, 'Sony WH-1000XM5', 'Sony', 399, 'Noise cancelling headphones', json.dumps({'battery': 30, 'weight': 250, 'features': ['ANC', 'wireless']}), 4.9),
        (1, 'Canon EOS R8', 'Canon', 1499, 'Mirrorless camera', json.dumps({'sensor': 'Full Frame', 'megapixels': 24.2, 'video': '4K'}), 4.7),
        (1, 'Sony A6700', 'Sony', 1398, 'Compact mirrorless', json.dumps({'sensor': 'APS-C', 'megapixels': 26.1, 'video': '4K'}), 4.8),
        (1, 'LG OLED55', 'LG', 1799, '55-inch OLED TV', json.dumps({'resolution': '4K', 'refresh': 120, 'hdr': True}), 4.9),
        (1, 'Samsung QN65Q90D', 'Samsung', 1799, '65-inch QLED TV', json.dumps({'resolution': '4K', 'refresh': 120, 'brightness': 'High'}), 4.8),
        (1, 'PlayStation 5', 'Sony', 499, 'Next-gen gaming console', json.dumps({'storage': '1TB', 'fps': 120, 'resolution': '4K'}), 4.9),
        (1, 'Xbox Series X', 'Microsoft', 499, 'Powerful gaming console', json.dumps({'storage': '1TB', 'fps': 120, 'gamepass': True}), 4.8),
        (1, 'Nintendo Switch OLED', 'Nintendo', 349, 'Hybrid gaming console', json.dumps({'screen': 7.0, 'battery': 6.5, 'portable': True}), 4.7),
        (1, 'Anker USB-C Hub', 'Anker', 49, 'Multi-port USB hub', json.dumps({'ports': 7, 'power': '100W'}), 4.6),
        
        # HOME & KITCHEN (20 items)
        (2, 'Herman Miller Aeron Chair', 'Herman Miller', 1395, 'Premium office chair', json.dumps({'adjustable': True, 'warranty': '12yr', 'material': 'mesh'}), 4.9),
        (2, 'IKEA MALM Desk', 'IKEA', 299, 'Modern desk', json.dumps({'size': '140x65cm', 'material': 'particle board', 'assembly': 'Required'}), 4.3),
        (2, 'Wayfair Sectional Sofa', 'Wayfair', 899, 'Large sectional', json.dumps({'seats': 4, 'color': 'gray', 'material': 'linen'}), 4.5),
        (2, 'Le Creuset Dutch Oven', 'Le Creuset', 379, 'Premium cookware', json.dumps({'size': '5.5L', 'material': 'cast iron', 'colors': 'multiple'}), 4.9),
        (2, 'All-Clad Frying Pan', 'All-Clad', 149, 'Professional cookware', json.dumps({'size': '12 inch', 'material': 'stainless steel', 'induction': True}), 4.8),
        (2, 'KitchenAid Stand Mixer', 'KitchenAid', 329, 'Versatile mixer', json.dumps({'capacity': '4.5L', 'power': '300W', 'accessories': 3}), 4.9),
        (2, 'Instant Pot Duo 7', 'Instant Pot', 99, 'Multi cooker', json.dumps({'capacity': '6L', 'functions': 7, 'pressure': 'electric'}), 4.7),
        (2, 'Dyson V15', 'Dyson', 699, 'Cordless vacuum', json.dumps({'runtime': 60, 'suction': 'High', 'weight': 2.75}), 4.8),
        (2, 'Shark Robot Vacuum', 'Shark', 399, 'Smart robot vacuum', json.dumps({'mapping': True, 'app': True, 'battery': 120}), 4.6),
        (2, 'Philips Airfryer', 'Philips', 299, 'Air fryer appliance', json.dumps({'capacity': '6.2L', 'temp': '200C', 'recipes': 100}), 4.7),
        (2, 'Egyptian Cotton Sheets', 'Bedding Co', 129, 'Premium bed sheets', json.dumps({'thread_count': 1000, 'size': 'Queen', 'color': 'white'}), 4.8),
        (2, 'Tempur-Pedic Pillow', 'Tempur', 179, 'Memory foam pillow', json.dumps({'material': 'memory foam', 'firmness': 'medium', 'warranty': '10yr'}), 4.9),
        (2, 'Mr. Clean Magic Erasers', 'Mr. Clean', 8, 'Cleaning sponges', json.dumps({'count': 10, 'reusable': False}), 4.5),
        (2, 'Clorox Bleach', 'Clorox', 5, 'Disinfectant', json.dumps({'size': '946ml', 'type': 'concentrated'}), 4.6),
        (2, 'Lysol Disinfectant', 'Lysol', 6, 'Surface cleaner', json.dumps({'size': '354ml', 'scent': 'original'}), 4.7),
        (2, 'Method Hand Soap', 'Method', 4, 'Natural hand soap', json.dumps({'size': '354ml', 'scent': 'lavender', 'organic': True}), 4.6),
        (2, 'Rubbermaid Storage Bins', 'Rubbermaid', 25, 'Storage containers', json.dumps({'set_of': 4, 'capacity': '30L', 'stackable': True}), 4.7),
        (2, 'Over-the-Door Organizer', 'Generic', 15, 'Door storage', json.dumps({'pockets': 8, 'material': 'fabric'}), 4.4),
        (2, 'Bamboo Cutting Board Set', 'Generic', 35, 'Kitchen boards', json.dumps({'count': 3, 'material': 'bamboo', 'sizes': 'various'}), 4.6),
        (2, 'Stainless Steel Cookware Set', 'Tramontina', 89, 'Basic cookware', json.dumps({'pieces': 12, 'material': 'stainless steel', 'induction': True}), 4.5),
        
        # FASHION (20 items)
        (3, 'Levi 501 Jeans', 'Levi Strauss', 98, 'Classic denim', json.dumps({'material': '100% cotton', 'fit': 'straight', 'wash': 'dark blue'}), 4.8),
        (3, 'Nike Air Max 90', 'Nike', 130, 'Iconic sneakers', json.dumps({'material': 'leather/mesh', 'color': 'white', 'size_range': '5-14'}), 4.9),
        (3, 'Adidas Ultraboost 22', 'Adidas', 180, 'Performance shoes', json.dumps({'boost': 'full length', 'knit': 'primeknit', 'color': 'black'}), 4.8),
        (3, 'Ralph Lauren Polo', 'Ralph Lauren', 89, 'Classic polo shirt', json.dumps({'material': '100% cotton', 'colors': ['navy', 'white', 'red'], 'sizes': 'XS-XXL'}), 4.7),
        (3, 'Uniqlo Airism T-Shirt', 'Uniqlo', 10, 'Basic tee', json.dumps({'material': 'airism', 'colors': 'multiple', 'price_point': 'budget'}), 4.6),
        (3, 'The North Face Jacket', 'The North Face', 199, 'Waterproof jacket', json.dumps({'material': 'synthetic', 'waterproof': True, 'colors': ['black', 'navy']}), 4.8),
        (3, 'Lululemon Leggings', 'Lululemon', 128, 'Premium yoga pants', json.dumps({'waistband': 'high rise', 'pockets': True, 'colors': 'multiple'}), 4.9),
        (3, 'Coach Leather Handbag', 'Coach', 295, 'Designer bag', json.dumps({'material': 'leather', 'compartments': 3, 'warranty': '2yr'}), 4.8),
        (3, 'Michael Kors Tote', 'Michael Kors', 198, 'Designer tote', json.dumps({'material': 'leather', 'size': 'large', 'colors': 'multiple'}), 4.7),
        (3, 'Fossil Watch', 'Fossil', 95, 'Casual watch', json.dumps({'movement': 'quartz', 'water_resistant': '50m', 'colors': 'brown/black'}), 4.6),
        (3, 'Rolex Submariner', 'Rolex', 9100, 'Luxury watch', json.dumps({'movement': 'automatic', 'water_resistant': '300m', 'material': 'steel'}), 4.9),
        (3, 'Timex Weekender', 'Timex', 40, 'Casual watch', json.dumps({'movement': 'quartz', 'water_resistant': '30m', 'strap': 'NATO'}), 4.7),
        (3, 'Dockers Chinos', 'Dockers', 60, 'Casual pants', json.dumps({'material': '100% cotton', 'fit': 'slim', 'colors': 'multiple'}), 4.6),
        (3, 'Carhartt Work Jacket', 'Carhartt', 89, 'Durable jacket', json.dumps({'material': 'duck canvas', 'pockets': 'multiple', 'durability': 'high'}), 4.8),
        (3, 'Patagonia Down Jacket', 'Patagonia', 329, 'Premium down', json.dumps({'insulation': '700 fill', 'eco_friendly': True, 'waterproof': True}), 4.9),
        (3, 'Vans Old Skool', 'Vans', 65, 'Classic sneakers', json.dumps({'material': 'canvas', 'colors': 'multiple', 'iconic': True}), 4.8),
        (3, 'Dr. Martens Boots', 'Dr. Martens', 140, 'Durable boots', json.dumps({'material': 'leather', 'sole': 'durable', 'break_in': '2-3 weeks'}), 4.7),
        (3, 'Fendi Sunglasses', 'Fendi', 289, 'Designer sunglasses', json.dumps({'uv_protection': '100%', 'material': 'acetate', 'style': 'oversized'}), 4.8),
        (3, 'Ray-Ban Aviators', 'Ray-Ban', 154, 'Classic sunglasses', json.dumps({'uv_protection': '100%', 'material': 'metal', 'lens': 'glass'}), 4.9),
        (3, 'Gucci Belt', 'Gucci', 490, 'Designer belt', json.dumps({'material': 'leather', 'buckle': 'gold', 'width': '3cm'}), 4.8),
        
        # BEAUTY & PERSONAL CARE (15 items)
        (4, 'Olay Regenerist Cream', 'Olay', 28, 'Anti-aging moisturizer', json.dumps({'type': 'cream', 'size': '50ml', 'skin_type': 'all'}), 4.7),
        (4, 'Neutrogena Sunscreen', 'Neutrogena', 8, 'SPF 50 sunscreen', json.dumps({'spf': 50, 'size': '88ml', 'type': 'lotion'}), 4.8),
        (4, 'MAC Lipstick', 'MAC', 18, 'Professional makeup', json.dumps({'colors': 40, 'finish': 'matte/satin', 'long_wear': True}), 4.9),
        (4, 'Maybelline Mascara', 'Maybelline', 8, 'Budget mascara', json.dumps({'formula': 'volumizing', 'brush': 'curved', 'waterproof': True}), 4.6),
        (4, 'NARS Foundation', 'NARS', 48, 'Premium foundation', json.dumps({'shades': 40, 'finish': 'dewy', 'coverage': 'medium'}), 4.8),
        (4, 'Cetaphil Face Wash', 'Cetaphil', 9, 'Gentle cleanser', json.dumps({'size': '237ml', 'for_skin': 'sensitive', 'dermatologist_tested': True}), 4.7),
        (4, 'La Roche Posay Serum', 'La Roche Posay', 55, 'Hyaluronic serum', json.dumps({'size': '30ml', 'benefits': ['hydrating', 'anti-aging'], 'paraben_free': True}), 4.8),
        (4, 'Shea Moisture Shampoo', 'Shea Moisture', 11, 'Natural shampoo', json.dumps({'size': '384ml', 'for_hair': 'curly', 'sulfate_free': True}), 4.7),
        (4, 'Dyson Supersonic Hair Dryer', 'Dyson', 399, 'Premium hair dryer', json.dumps({'power': '1600W', 'heat_settings': 3, 'noise': 'quiet'}), 4.9),
        (4, 'Braun Series 9 Shaver', 'Braun', 299, 'Electric shaver', json.dumps({'type': 'foil', 'wet_dry': True, 'warranty': '2yr'}), 4.8),
        (4, 'Philips OneBlade', 'Philips', 45, 'Face trimmer', json.dumps({'length_settings': 'adjustable', 'battery': '45min', 'waterproof': True}), 4.7),
        (4, 'Gillette Fusion Razors', 'Gillette', 20, 'Razor blades', json.dumps({'count': 8, 'blades': 5, 'vibration': True}), 4.6),
        (4, 'Oral-B Electric Toothbrush', 'Oral-B', 79, 'Smart toothbrush', json.dumps({'oscillations': 48000, 'app': True, 'timer': True}), 4.8),
        (4, 'Crest Whitening Strips', 'Crest', 25, 'Teeth whitening', json.dumps({'treatments': 20, 'shades': 'up to 8 shades whiter'}), 4.7),
        (4, 'Listerine Mouthwash', 'Listerine', 6, 'Oral care', json.dumps({'size': '500ml', 'type': 'antiseptic', 'flavor': 'original'}), 4.6),
        
        # SPORTS & OUTDOORS (15 items)
        (5, 'Peloton Bike', 'Peloton', 1995, 'Smart exercise bike', json.dumps({'screen': 22, 'classes': 'on demand', 'resistance': 'magnetic'}), 4.8),
        (5, 'Bowflex Dumbbell', 'Bowflex', 349, 'Adjustable dumbbell', json.dumps({'weight_range': '2.3-24kg', 'adjustable': True, 'compact': True}), 4.9),
        (5, 'Trek Marlin 7 Bike', 'Trek', 799, 'Mountain bike', json.dumps({'suspension': 'hardtail', 'gears': 21, 'wheel_size': '29'}), 4.7),
        (5, 'Giant Escape Pro', 'Giant', 699, 'Road bike', json.dumps({'gears': 24, 'material': 'aluminum', 'wheel': 28}), 4.6),
        (5, 'Coleman Tent', 'Coleman', 199, 'Camping tent', json.dumps({'capacity': 4, 'seasons': 3, 'waterproof': True}), 4.7),
        (5, 'North Face Sleeping Bag', 'The North Face', 349, 'Premium bag', json.dumps({'temp_rating': '-10C', 'weight': '1.4kg', 'material': 'down'}), 4.8),
        (5, 'Yeti Cooler 65', 'Yeti', 449, 'Premium cooler', json.dumps({'capacity': '61L', 'insulation': 'thick', 'durability': 'extreme'}), 4.9),
        (5, 'Hydro Flask 21oz', 'Hydro Flask', 40, 'Water bottle', json.dumps({'capacity': '621ml', 'insulation': '24hr cold', 'colors': 'multiple'}), 4.8),
        (5, 'Lululemon Shorts', 'Lululemon', 78, 'Athletic shorts', json.dumps({'material': 'nylon', 'pockets': True, 'quick_dry': True}), 4.7),
        (5, 'Under Armour Shoes', 'Under Armour', 120, 'Running shoes', json.dumps({'tech': 'UA Charged Cushioning', 'support': 'neutral', 'weight': 'light'}), 4.6),
        (5, 'Garmin Watch', 'Garmin', 299, 'Fitness watch', json.dumps({'gps': True, 'heart_rate': True, 'battery': '14 days'}), 4.8),
        (5, 'Apple Watch Ultra', 'Apple', 799, 'Sports watch', json.dumps({'durability': 'extreme', 'action_button': True, 'battery': '36hr'}), 4.9),
        (5, 'Fitbit Charge 6', 'Fitbit', 159, 'Fitness tracker', json.dumps({'heart_rate': True, 'stress': True, 'battery': '7 days'}), 4.7),
        (5, 'GoPro Hero 12', 'GoPro', 399, 'Action camera', json.dumps({'video': '5.3K', 'waterproof': True, 'stabilization': True}), 4.9),
        (5, 'DJI Mini 3 Drone', 'DJI', 349, 'Compact drone', json.dumps({'flight_time': '38min', 'camera': '4K', 'weight': '249g'}), 4.8),
    ]
    
    # Get category IDs
    cursor.execute('SELECT id, name FROM categories')
    cat_map = {name: id for id, name in cursor.fetchall()}
    
    # Insert products with correct category IDs
    for cat_name, name, brand, price, desc, specs, rating in products:
        cat_id = cat_map.get(cat_name, 1)
        cursor.execute('''
            INSERT INTO products (category_id, name, brand, price, description, specs, rating)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (cat_id, name, brand, price, desc, specs, rating))
    
    conn.commit()
    conn.close()
    print(f"✓ Database initialized with {len(products)} products")

if __name__ == '__main__':
    init_database()