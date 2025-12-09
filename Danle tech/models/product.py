import mysql.connector
from config import DB_CONFIG

class Product:
    """Model para gerenciar produtos"""
    
    @staticmethod
    def get_db():
        return mysql.connector.connect(**DB_CONFIG)
    
    @staticmethod
    def get_all(limit=20):
        """Retorna todos os produtos ordenados por data"""
        try:
            conn = Product.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM products ORDER BY created_at DESC LIMIT %s", (limit,))
            products = cur.fetchall()
            cur.close()
            conn.close()
            return products
        except Exception as e:
            print(f"Erro ao buscar produtos: {e}")
            return []
    
    @staticmethod
    def get_by_id(product_id):
        """Busca um produto pelo ID"""
        try:
            conn = Product.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM products WHERE id = %s", (product_id,))
            product = cur.fetchone()
            cur.close()
            conn.close()
            return product
        except Exception as e:
            print(f"Erro ao buscar produto: {e}")
            return None
    
    @staticmethod
    def get_by_ids(product_ids):
        """Busca múltiplos produtos pelos IDs"""
        if not product_ids:
            return []
        try:
            conn = Product.get_db()
            cur = conn.cursor(dictionary=True)
            ids_tuple = tuple(map(int, product_ids))
            query = "SELECT * FROM products WHERE id IN (%s)" % (','.join(['%s']*len(ids_tuple)))
            cur.execute(query, ids_tuple)
            products = cur.fetchall()
            cur.close()
            conn.close()
            return products
        except Exception as e:
            print(f"Erro ao buscar produtos: {e}")
            return []
    
    @staticmethod
    def create(name, description, price, stock, image_url):
        """Cria um novo produto"""
        try:
            conn = Product.get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO products (name, description, price, stock, image_url) VALUES (%s, %s, %s, %s, %s)",
                (name, description, float(price), int(stock), image_url)
            )
            conn.commit()
            product_id = cur.lastrowid
            cur.close()
            conn.close()
            return {'success': True, 'product_id': product_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def update(product_id, name, description, price, stock, image_url):
        """Atualiza um produto"""
        try:
            conn = Product.get_db()
            cur = conn.cursor()
            cur.execute(
                "UPDATE products SET name=%s, description=%s, price=%s, stock=%s, image_url=%s WHERE id=%s",
                (name, description, float(price), int(stock), image_url, product_id)
            )
            conn.commit()
            cur.close()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def delete(product_id):
        """Deleta um produto"""
        try:
            conn = Product.get_db()
            cur = conn.cursor()
            cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
            conn.commit()
            cur.close()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def decrease_stock(product_id, quantity):
        """Diminui o estoque de um produto"""
        try:
            conn = Product.get_db()
            cur = conn.cursor()
            cur.execute("UPDATE products SET stock = stock - %s WHERE id = %s", (quantity, product_id))
            conn.commit()
            cur.close()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}