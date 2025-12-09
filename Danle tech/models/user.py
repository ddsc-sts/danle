import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG
from werkzeug.security import generate_password_hash, check_password_hash

class User:
    """Model para gerenciar usuários"""
    
    @staticmethod
    def get_db():
        return mysql.connector.connect(**DB_CONFIG)
    
    @staticmethod
    def create(name, email, password):
        """Cria um novo usuário"""
        try:
            conn = User.get_db()
            cur = conn.cursor()
            pw_hash = generate_password_hash(password)
            cur.execute(
                "INSERT INTO users (name, email, password_hash, is_admin) VALUES (%s, %s, %s, %s)",
                (name, email, pw_hash, 0)
            )
            conn.commit()
            user_id = cur.lastrowid
            cur.close()
            conn.close()
            return {'success': True, 'user_id': user_id}
        except mysql.connector.IntegrityError:
            return {'success': False, 'error': 'E-mail já cadastrado'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def get_by_email(email):
        """Busca usuário por email"""
        try:
            conn = User.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cur.fetchone()
            cur.close()
            conn.close()
            return user
        except Exception as e:
            print(f"Erro ao buscar usuário: {e}")
            return None
    
    @staticmethod
    def get_by_id(user_id):
        """Busca usuário por ID"""
        try:
            conn = User.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            user = cur.fetchone()
            cur.close()
            conn.close()
            return user
        except Exception as e:
            print(f"Erro ao buscar usuário: {e}")
            return None
    
    @staticmethod
    def verify_password(user, password):
        """Verifica se a senha está correta"""
        if not user:
            return False
        return check_password_hash(user['password_hash'], password)
    
    @staticmethod
    def create_admin(name, email, password):
        """Cria um usuário admin"""
        try:
            conn = User.get_db()
            cur = conn.cursor()
            pw_hash = generate_password_hash(password)
            cur.execute(
                "INSERT INTO users (name, email, password_hash, is_admin) VALUES (%s, %s, %s, %s)",
                (name, email, pw_hash, 1)
            )
            conn.commit()
            cur.close()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}