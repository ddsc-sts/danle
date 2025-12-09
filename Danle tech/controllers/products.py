from models.product import Product
from models.utils import Logger
from flask import session

class ProductsController:
    """Controlador para produtos"""
    
    @staticmethod
    def get_all(limit=20):
        """Retorna todos os produtos"""
        return Product.get_all(limit)
    
    @staticmethod
    def get_product(product_id):
        """Retorna um produto específico"""
        return Product.get_by_id(product_id)
    
    @staticmethod
    def get_products_by_ids(product_ids):
        """Retorna múltiplos produtos pelos IDs"""
        return Product.get_by_ids(product_ids)
    
    @staticmethod
    def create_product(name, description, price, stock, image_url):
        """Cria um novo produto (admin)"""
        # Validação
        if not name or not description:
            return {'success': False, 'message': 'Preencha todos os campos obrigatórios.'}
        
        try:
            price = float(price or 0)
            stock = int(stock or 0)
        except (ValueError, TypeError):
            return {'success': False, 'message': 'Preço ou estoque inválidos.'}
        
        result = Product.create(name, description, price, stock, image_url)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'create_product', name)
        
        return result
    
    @staticmethod
    def update_product(product_id, name, description, price, stock, image_url):
        """Atualiza um produto (admin)"""
        # Validação
        if not name or not description:
            return {'success': False, 'message': 'Preencha todos os campos obrigatórios.'}
        
        try:
            price = float(price or 0)
            stock = int(stock or 0)
        except (ValueError, TypeError):
            return {'success': False, 'message': 'Preço ou estoque inválidos.'}
        
        result = Product.update(product_id, name, description, price, stock, image_url)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'update_product', f'{product_id}')
        
        return result
    
    @staticmethod
    def delete_product(product_id):
        """Deleta um produto (admin)"""
        result = Product.delete(product_id)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'delete_product', f'{product_id}')
        
        return result