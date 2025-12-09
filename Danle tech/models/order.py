import mysql.connector
from config import DB_CONFIG

class Order:
    """Model para gerenciar pedidos"""
    
    @staticmethod
    def get_db():
        return mysql.connector.connect(**DB_CONFIG)
    
    @staticmethod
    def create(user_id, total, payment_method, status='pendente'):
        """Cria um novo pedido"""
        try:
            conn = Order.get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO orders (user_id, total, payment_method, status) VALUES (%s, %s, %s, %s)",
                (user_id, float(total), payment_method, status)
            )
            conn.commit()
            order_id = cur.lastrowid
            cur.close()
            conn.close()
            return {'success': True, 'order_id': order_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def add_item(order_id, product_id, quantity, price):
        """Adiciona um item ao pedido"""
        try:
            conn = Order.get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)",
                (order_id, product_id, int(quantity), float(price))
            )
            conn.commit()
            cur.close()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def get_all_admin(limit=None):
        """Retorna todos os pedidos para admin"""
        try:
            conn = Order.get_db()
            cur = conn.cursor(dictionary=True)
            query = "SELECT o.*, u.name AS user_name FROM orders o JOIN users u ON o.user_id = u.id ORDER BY o.created_at DESC"
            if limit:
                query += f" LIMIT {limit}"
            cur.execute(query)
            orders = cur.fetchall()
            cur.close()
            conn.close()
            return orders
        except Exception as e:
            print(f"Erro ao buscar pedidos: {e}")
            return []
    
    @staticmethod
    def get_by_id(order_id):
        """Busca um pedido pelo ID"""
        try:
            conn = Order.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
            order = cur.fetchone()
            cur.close()
            conn.close()
            return order
        except Exception as e:
            print(f"Erro ao buscar pedido: {e}")
            return None
        