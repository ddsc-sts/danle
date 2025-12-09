from models.maintenance import Maintenance
from models.utils import Logger
from flask import session

class MaintenanceController:
    """Controlador para solicitações de manutenção"""
    
    @staticmethod
    def request_maintenance(title, description):
        """Cria uma nova solicitação de manutenção"""
        # Validação
        title = title.strip() if title else ''
        description = description.strip() if description else ''
        
        if not title or not description:
            return {'success': False, 'message': 'Preencha título e descrição.'}
        
        result = Maintenance.create(session['user']['id'], title, description)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'request_maintenance', title)
        
        return result
    
    @staticmethod
    def get_user_maintenances(user_id):
        """Retorna todas as manutenções de um usuário"""
        return Maintenance.get_by_user(user_id)
    
    @staticmethod
    def get_all_admin():
        """Retorna todas as manutenções para admin"""
        return Maintenance.get_all_admin()
    
    @staticmethod
    def update_maintenance(maintenance_id, status, expected_delivery=None):
        """Atualiza uma manutenção (admin)"""
        if status not in ['pendente', 'em_andamento', 'concluido', 'cancelado']:
            return {'success': False, 'message': 'Status inválido.'}
        
        result = Maintenance.update_status(maintenance_id, status, expected_delivery)
        
        if result['success']:
            Logger.log_action(session['user']['id'], 'update_maintenance', f'{maintenance_id} -> {status}')
        
        return result