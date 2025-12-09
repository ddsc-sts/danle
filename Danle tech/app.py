from flask import Flask
from config import SECRET_KEY
from routes import register_routes

def create_app():
    """Factory para criar e configurar a aplicação Flask"""
    app = Flask(__name__)
    app.secret_key = SECRET_KEY
    
    # Registra todas as rotas
    register_routes(app)
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)