from models.order import Order
from models.product import Product
from models.utils import Logger, QRCodeGenerator
from controllers.cart import CartController
from flask import session

class OrdersController:
    """Controlador para pedidos"""
    
    @staticmethod
    def checkout(payment_method='dinheiro'):
        """Processa o checkout"""
        cart = CartController.get_cart()
        
        if not cart:
            return {'success': False, 'message': 'Carrinho vazio.'}
        
        # Busca os produtos
        product_ids = list(cart.keys())
        products = Product.get_by_ids(product_ids)
        
        # Calcula total e valida estoque
        total = 0.0
        items_to_process = []
        
        for product in products:
            qty = int(cart.get(str(product['id']), 0))
            
            if qty > product['stock']:
                return {
                    'success': False,
                    'message': f"Estoque insuficiente para {product['name']}."
                }
            
            subtotal = float(product['price']) * qty
            total += subtotal
            items_to_process.append({
                'product_id': product['id'],
                'name': product['name'],
                'price': product['price'],
                'qty': qty
            })
        
        # Cria o pedido
        order_result = Order.create(
            session['user']['id'],
            total,
            payment_method
        )
        
        if not order_result['success']:
            return order_result
        
        order_id = order_result['order_id']
        
        # Adiciona itens e diminui estoque
        for item in items_to_process:
            Order.add_item(order_id, item['product_id'], item['qty'], item['price'])
            Product.decrease_stock(item['product_id'], item['qty'])
        
        # Log
        Logger.log_action(
            session['user']['id'],
            'create_order',
            f'order:{order_id} total:{total}'
        )
        
        # Limpa carrinho
        CartController.clear_cart()
        
        # Se PIX, gera QR Code
        if payment_method == 'pix':
            pix_data = f'pix://pagamento?valor={total:.2f}&order={order_id}'
            qr_buffer = QRCodeGenerator.generate(pix_data)
            return {
                'success': True,
                'order_id': order_id,
                'total': total,
                'payment_method': 'pix',
                'qr_code': qr_buffer
            }
        
        return {
            'success': True,
            'order_id': order_id,
            'total': total,
            'payment_method': payment_method
        }
    
    @staticmethod
    def get_all_admin():
        """Retorna todos os pedidos para admin"""
        return Order.get_all_admin()
    
    @staticmethod
    def get_order(order_id):
        """Retorna um pedido específico"""
        return Order.get_by_id(order_id)