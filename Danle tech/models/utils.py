import mysql.connector
from config import DB_CONFIG
import qrcode
from io import BytesIO

class Logger:
    """Model para gerenciar logs"""
    
    @staticmethod
    def get_db():
        return mysql.connector.connect(**DB_CONFIG)
    
    @staticmethod
    def log_action(user_id, action, details=''):
        """Registra uma ação do usuário"""
        try:
            conn = Logger.get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO logs (user_id, action, details) VALUES (%s, %s, %s)",
                (user_id, action, details)
            )
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print(f'Erro ao fazer log: {e}')


class QRCodeGenerator:
    """Model para gerar QR Codes"""
    
    @staticmethod
    def generate(data, box_size=10, border=4):
        """Gera um QR Code a partir de dados"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=box_size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buf = BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        
        return buf