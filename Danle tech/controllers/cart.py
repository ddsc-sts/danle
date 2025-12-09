from models.product import Product
from flask import session

class CartController:
    """Controlador para carrinho de compras"""
    
    @staticmethod
    def get_cart():
        """Retorna o carrinho atual da sessão"""
        return session.get('cart', {})
    
    @staticmethod
    def add_to_cart(product_id, qty=1):
        """Adiciona um produto ao carrinho"""
        try:
            qty = int(qty)
            if qty <= 0:
                return {'success': False, 'message': 'Quantidade inválida.'}
        except (ValueError, TypeError):
            return {'success': False, 'message': 'Quantidade inválida.'}
        
        # Verifica se o produto existe
        product = Product.get_by_id(product_id)
        if not product:
            return {'success': False, 'message': 'Produto não encontrado.'}
        
        cart = CartController.get_cart()
        product_key = str(product_id)
        cart[product_key] = cart.get(product_key, 0) + qty
        session['cart'] = cart
        
        return {'success': True, 'message': 'Produto adicionado ao carrinho.'}
    
    @staticmethod
    def remove_from_cart(product_id):
        """Remove um produto do carrinho"""
        cart = CartController.get_cart()
        product_key = str(product_id)
        
        if product_key in cart:
            cart.pop(product_key)
            session['cart'] = cart
            return {'success': True, 'message': 'Produto removido do carrinho.'}
        
        return {'success': False, 'message': 'Produto não encontrado no carrinho.'}
    
    @staticmethod
    def get_cart_items():
        """Retorna os itens do carrinho com detalhes dos produtos"""
        cart = CartController.get_cart()
        
        if not cart:
            return {'items': [], 'total': 0.0}
        
        product_ids = list(cart.keys())
        products = Product.get_by_ids(product_ids)
        
        items = []
        total = 0.0
        
        for product in products:
            qty = cart.get(str(product['id']), 0)
            subtotal = float(product['price']) * int(qty)
            items.append({
                'product': product,
                'qty': int(qty),
                'subtotal': subtotal
            })
            total += subtotal
        
        return {'items': items, 'total': total}
    
    @staticmethod
    def clear_cart():
        """Limpa o carrinho"""
        session.pop('cart', None)
        return {'success': True}