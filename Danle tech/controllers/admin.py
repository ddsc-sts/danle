from models.product import Product
from models.maintenance import Maintenance
from models.order import Order
from models.utils import Logger
from flask import session

class AdminController:
    """Controlador para operações administrativas"""
    
    # ---------- PRODUTOS ----------
    
    @staticmethod
    def get_all_products():
        """Retorna todos os produtos para admin"""
        return Product.get_all(limit=None)
    
    @staticmethod
    def create_product(name, description, price, stock, image_url):
        """Cria um novo produto"""
        # Validação
        if not name or not description:
            return {'success': False, 'message': 'Preencha todos os campos obrigatórios.'}
        
        try:
            price = float(price or 0)
            stock = int(stock or 0)
            
            if price < 0 or stock < 0:
                return {'success': False, 'message': 'Preço e estoque devem ser positivos.'}
        except (ValueError, TypeError):
            return {'success': False, 'message': 'Preço ou estoque inválidos.'}
        
        result = Product.create(name, description, price, stock, image_url)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'admin_create_product', f'{name}')
        
        return result
    
    @staticmethod
    def update_product(product_id, name, description, price, stock, image_url):
        """Atualiza um produto existente"""
        # Validação
        if not name or not description:
            return {'success': False, 'message': 'Preencha todos os campos obrigatórios.'}
        
        try:
            price = float(price or 0)
            stock = int(stock or 0)
            
            if price < 0 or stock < 0:
                return {'success': False, 'message': 'Preço e estoque devem ser positivos.'}
        except (ValueError, TypeError):
            return {'success': False, 'message': 'Preço ou estoque inválidos.'}
        
        result = Product.update(product_id, name, description, price, stock, image_url)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'admin_update_product', f'{product_id}')
        
        return result
    
    @staticmethod
    def delete_product(product_id):
        """Deleta um produto"""
        # Validação: verifica se o produto existe
        product = Product.get_by_id(product_id)
        if not product:
            return {'success': False, 'message': 'Produto não encontrado.'}
        
        result = Product.delete(product_id)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'admin_delete_product', f'{product_id}')
        
        return result
    
    # ---------- MANUTENÇÃO ----------
    
    @staticmethod
    def get_all_maintenances():
        """Retorna todas as solicitações de manutenção"""
        return Maintenance.get_all_admin()
    
    @staticmethod
    def update_maintenance(maintenance_id, status, expected_delivery=None):
        """Atualiza status de uma manutenção"""
        # Validação de status
        valid_statuses = ['pendente', 'em_andamento', 'concluido', 'cancelado']
        if status not in valid_statuses:
            return {'success': False, 'message': f'Status inválido. Opções: {", ".join(valid_statuses)}'}
        
        result = Maintenance.update_status(maintenance_id, status, expected_delivery)
        
        if result['success']:
            Logger.log_action(
                session['user']['id'],
                'admin_update_maintenance',
                f'{maintenance_id} -> {status}'
            )
        
        return result
    
    # ---------- PEDIDOS ----------
    
    @staticmethod
    def get_all_orders():
        """Retorna todos os pedidos"""
        return Order.get_all_admin()
    
    @staticmethod
    def get_order_details(order_id):
        """Retorna detalhes de um pedido específico"""
        return Order.get_by_id(order_id)
    
    # ---------- DASHBOARD ----------
    
    @staticmethod
    def get_dashboard_stats():
        """Retorna estatísticas para o dashboard admin"""
        try:
            import mysql.connector
            from config import DB_CONFIG
            
            conn = mysql.connector.connect(**DB_CONFIG)
            cur = conn.cursor(dictionary=True)
            
            # Total de produtos
            cur.execute("SELECT COUNT(*) as total FROM products")
            total_products = cur.fetchone()['total']
            
            # Total de pedidos
            cur.execute("SELECT COUNT(*) as total FROM orders")
            total_orders = cur.fetchone()['total']
            
            # Total de usuários
            cur.execute("SELECT COUNT(*) as total FROM users")
            total_users = cur.fetchone()['total']
            
            # Receita total
            cur.execute("SELECT COALESCE(SUM(total), 0) as revenue FROM orders WHERE status = 'concluido'")
            revenue = cur.fetchone()['revenue']
            
            # Manutenções pendentes
            cur.execute("SELECT COUNT(*) as total FROM maintenance WHERE status = 'pendente'")
            pending_maintenance = cur.fetchone()['total']
            
            cur.close()
            conn.close()
            
            return {
                'total_products': total_products,
                'total_orders': total_orders,
                'total_users': total_users,
                'revenue': float(revenue),
                'pending_maintenance': pending_maintenance
            }
        except Exception as e:
            print(f"Erro ao buscar stats: {e}")
            return {
                'total_products': 0,
                'total_orders': 0,
                'total_users': 0,
                'revenue': 0.0,
                'pending_maintenance': 0
            }