from flask import session, redirect, url_for, flash, render_template, request
from models.user import User
from models.utils import Logger
from functools import wraps

class AuthController:
    """Controlador para autenticação"""
    
    @staticmethod
    def register(name, email, password):
        """Registra um novo usuário"""
        # Validação
        if not name or not email or not password:
            return {'success': False, 'message': 'Preencha todos os campos.'}
        
        email = email.strip().lower()
        name = name.strip()
        
        # Cria usuário via model
        result = User.create(name, email, password)
        
        if result['success']:
            Logger.log_action(result['user_id'], 'register', f'Usuário {email} registrado')
        
        return result
    
    @staticmethod
    def login(email, password):
        """Faz login do usuário"""
        email = email.lower().strip()
        
        user = User.get_by_email(email)
        
        if user and User.verify_password(user, password):
            # Cria sessão
            session['user'] = {
                'id': user['id'],
                'email': user['email'],
                'name': user['name'],
                'is_admin': bool(user['is_admin'])
            }
            Logger.log_action(user['id'], 'login', '')
            return {'success': True, 'message': 'Login efetuado com sucesso.'}
        else:
            return {'success': False, 'message': 'Email ou senha incorretos.'}
    
    @staticmethod
    def logout():
        """Faz logout do usuário"""
        if session.get('user'):
            Logger.log_action(session['user']['id'], 'logout', '')
        session.pop('user', None)
        return True
    
    @staticmethod
    def create_admin(name, email, password, secret):
        """Cria um usuário admin (requer secret code)"""
        if secret != 'CREATE_ADMIN_SECRET':
            return {'success': False, 'message': 'Secret inválido'}
        
        result = User.create_admin(name, email, password)
        return result


# Decoradores
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user'):
            flash('Faça login para acessar esta página.', 'warning')
            return redirect(url_for('login', next=request.path))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user'):
            flash('Faça login para acessar esta página.', 'warning')
            return redirect(url_for('login'))
        if not session['user'].get('is_admin'):
            flash('Acesso negado: área administrativa.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated