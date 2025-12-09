from flask import render_template, request, redirect, url_for, session, flash, send_file

# Controllers
from controllers.auth import AuthController, login_required, admin_required
from controllers.products import ProductsController
from controllers.cart import CartController
from controllers.orders import OrdersController
from controllers.maintenance import MaintenanceController
from controllers.admin import AdminController
from models.utils import QRCodeGenerator

def register_routes(app):
    """Registra todas as rotas da aplicação"""
    
    # ========== ROTAS PÚBLICAS ==========
    
    @app.route('/')
    def index():
        """Página inicial com produtos"""
        products = ProductsController.get_all()
        return render_template('index.html', products=products)
    
    
    @app.route('/produto/<int:product_id>')
    def product(product_id):
        """Detalhes do produto"""
        product = ProductsController.get_product(product_id)
        if not product:
            flash('Produto não encontrado.', 'warning')
            return redirect(url_for('index'))
        return render_template('product.html', product=product)
    
    
    # ========== AUTENTICAÇÃO ==========
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        """Registro de novo usuário"""
        if request.method == 'POST':
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
            
            result = AuthController.register(name, email, password)
            
            if result['success']:
                flash('Cadastro realizado com sucesso. Faça login.', 'success')
                return redirect(url_for('login'))
            else:
                flash(result.get('error', 'Erro ao cadastrar'), 'danger')
        
        return render_template('register.html')
    
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Login de usuário"""
        if request.method == 'POST':
            email = request.form.get('email', '').lower()
            password = request.form.get('password', '')
            
            result = AuthController.login(email, password)
            
            if result['success']:
                flash(result['message'], 'success')
                return redirect(url_for('index'))
            else:
                flash(result['message'], 'danger')
        
        return render_template('login.html')
    
    
    @app.route('/logout')
    def logout():
        """Logout de usuário"""
        AuthController.logout()
        flash('Sessão encerrada.', 'info')
        return redirect(url_for('index'))
    
    
    # ========== CARRINHO ==========
    
    @app.route('/cart')
    def cart():
        """Exibe o carrinho"""
        cart_data = CartController.get_cart_items()
        return render_template('cart.html', items=cart_data['items'], total=cart_data['total'])
    
    
    @app.route('/cart/add/<int:product_id>', methods=['POST'])
    def add_to_cart(product_id):
        """Adiciona produto ao carrinho"""
        qty = request.form.get('qty', 1)
        result = CartController.add_to_cart(product_id, qty)
        
        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(result['message'], 'warning')
        
        return redirect(request.referrer or url_for('index'))
    
    
    @app.route('/cart/remove/<int:product_id>', methods=['POST'])
    def remove_from_cart(product_id):
        """Remove produto do carrinho"""
        result = CartController.remove_from_cart(product_id)
        flash(result['message'], 'info' if result['success'] else 'warning')
        return redirect(url_for('cart'))
    
    
    # ========== CHECKOUT ==========
    
    @app.route('/checkout', methods=['POST'])
    @login_required
    def checkout():
        """Processa o checkout"""
        payment_method = request.form.get('payment_method', 'dinheiro')
        result = OrdersController.checkout(payment_method)
        
        if not result['success']:
            flash(result['message'], 'danger')
            return redirect(url_for('cart'))
        
        # Se PIX, retorna QR Code
        if result.get('payment_method') == 'pix':
            return send_file(
                result['qr_code'],
                mimetype='image/png'
            )
        
        # Outros métodos de pagamento
        flash('Compra realizada com sucesso!', 'success')
        return render_template(
            'checkout_success.html',
            order_id=result['order_id'],
            total=result['total']
        )
    
    
    # ========== MANUTENÇÃO ==========
    
    @app.route('/maintenance/request', methods=['GET', 'POST'])
    @login_required
    def request_maintenance():
        """Solicita manutenção"""
        if request.method == 'POST':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            
            result = MaintenanceController.request_maintenance(title, description)
            
            if result['success']:
                flash('Solicitação enviada com sucesso.', 'success')
                return redirect(url_for('profile'))
            else:
                flash(result['message'], 'warning')
        
        return render_template('request_maintenance.html')
    
    
    # ========== PERFIL DO USUÁRIO ==========
    
    @app.route('/profile')
    @login_required
    def profile():
        """Perfil do usuário com histórico de manutenções"""
        maintenances = MaintenanceController.get_user_maintenances(session['user']['id'])
        return render_template('profile.html', maintenances=maintenances)
    
    
    # ========== PAINEL ADMIN ==========
    
    @app.route('/admin')
    @admin_required
    def admin_panel():
        """Painel administrativo com dashboard"""
        stats = AdminController.get_dashboard_stats()
        return render_template('admin_panel.html', stats=stats)
    
    
    # ========== ADMIN: PRODUTOS ==========
    
    @app.route('/admin/products')
    @admin_required
    def admin_products():
        """Lista todos os produtos para admin"""
        products = AdminController.get_all_products()
        return render_template('admin_products.html', products=products)
    
    
    @app.route('/admin/products/new', methods=['POST'])
    @admin_required
    def admin_create_product():
        """Cria novo produto"""
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '')
        price = request.form.get('price', 0)
        stock = request.form.get('stock', 0)
        image_url = request.form.get('image_url', '')
        
        result = AdminController.create_product(name, description, price, stock, image_url)
        
        if result['success']:
            flash('Produto criado com sucesso.', 'success')
        else:
            flash(result['message'], 'danger')
        
        return redirect(url_for('admin_products'))
    
    
    @app.route('/admin/products/edit/<int:product_id>', methods=['POST'])
    @admin_required
    def admin_edit_product(product_id):
        """Edita um produto existente"""
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '')
        price = request.form.get('price', 0)
        stock = request.form.get('stock', 0)
        image_url = request.form.get('image_url', '')
        
        result = AdminController.update_product(product_id, name, description, price, stock, image_url)
        
        if result['success']:
            flash('Produto atualizado com sucesso.', 'success')
        else:
            flash(result['message'], 'danger')
        
        return redirect(url_for('admin_products'))
    
    
    @app.route('/admin/products/delete/<int:product_id>', methods=['POST'])
    @admin_required
    def admin_delete_product(product_id):
        """Deleta um produto"""
        result = AdminController.delete_product(product_id)
        
        if result['success']:
            flash('Produto excluído com sucesso.', 'info')
        else:
            flash(result['message'], 'danger')
        
        return redirect(url_for('admin_products'))
    
    
    # ========== ADMIN: MANUTENÇÃO ==========
    
    @app.route('/admin/maintenance')
    @admin_required
    def admin_maintenance():
        """Lista todas as manutenções para admin"""
        maintenances = AdminController.get_all_maintenances()
        return render_template('admin_maintenance.html', maintenances=maintenances)
    
    
    @app.route('/admin/maintenance/update/<int:mid>', methods=['POST'])
    @admin_required
    def admin_update_maintenance(mid):
        """Atualiza status de manutenção"""
        status = request.form.get('status', 'pendente')
        expected_delivery = request.form.get('expected_delivery') or None
        
        result = AdminController.update_maintenance(mid, status, expected_delivery)
        
        if result['success']:
            flash('Manutenção atualizada com sucesso.', 'success')
        else:
            flash(result['message'], 'danger')
        
        return redirect(url_for('admin_maintenance'))
    
    
    # ========== ADMIN: PEDIDOS ==========
    
    @app.route('/admin/orders')
    @admin_required
    def admin_orders():
        """Lista todos os pedidos para admin"""
        orders = AdminController.get_all_orders()
        return render_template('admin_orders.html', orders=orders)
    
    
    # ========== UTILITÁRIOS ==========
    
    @app.route('/create_admin', methods=['POST'])
    def create_admin():
        """Cria admin inicial (usar apenas uma vez)"""
        secret = request.form.get('secret', '')
        name = request.form.get('name', '')
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        
        result = AuthController.create_admin(name, email, password, secret)
        
        if result['success']:
            return 'Admin criado com sucesso!', 201
        else:
            return result['message'], 403
    
    
    @app.route('/qrcode/<string:data>')
    def generate_qrcode(data):
        """Gera QR Code a partir de dados"""
        qr_buffer = QRCodeGenerator.generate(data)
        return send_file(qr_buffer, mimetype='image/png')