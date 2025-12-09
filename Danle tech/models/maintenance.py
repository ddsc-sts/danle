import mysql.connector
from config import DB_CONFIG

class Maintenance:
    """Model para gerenciar solicitações de manutenção"""
    
    @staticmethod
    def get_db():
        return mysql.connector.connect(**DB_CONFIG)
    
    @staticmethod
    def create(user_id, title, description):
        """Cria uma nova solicitação de manutenção"""
        try:
            conn = Maintenance.get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO maintenance (user_id, title, description, status) VALUES (%s, %s, %s, %s)",
                (user_id, title, description, 'pendente')
            )
            conn.commit()
            maint_id = cur.lastrowid
            cur.close()
            conn.close()
            return {'success': True, 'maintenance_id': maint_id}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def get_by_user(user_id):
        """Retorna todas as manutenções de um usuário"""
        try:
            conn = Maintenance.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT * FROM maintenance WHERE user_id = %s ORDER BY created_at DESC",
                (user_id,)
            )
            maintenances = cur.fetchall()
            cur.close()
            conn.close()
            return maintenances
        except Exception as e:
            print(f"Erro ao buscar manutenções: {e}")
            return []
    
    @staticmethod
    def get_all_admin():
        """Retorna todas as manutenções para admin"""
        try:
            conn = Maintenance.get_db()
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT m.*, u.email AS user_email, u.name AS user_name FROM maintenance m JOIN users u ON m.user_id = u.id ORDER BY m.created_at DESC"
            )
            items = cur.fetchall()
            cur.close()
            conn.close()
            return items
        except Exception as e:
            print(f"Erro ao buscar manutenções: {e}")
            return []
    
    @staticmethod
    def update_status(maintenance_id, status, expected_delivery=None):
        """Atualiza o status de uma manutenção"""
        try:
            conn = Maintenance.get_db()
            cur = conn.cursor()
            cur.execute(
                "UPDATE maintenance SET status=%s, expected_delivery=%s WHERE id=%s",
                (status, expected_delivery, maintenance_id)
            )
            conn.commit()
            cur.close()
            conn.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}