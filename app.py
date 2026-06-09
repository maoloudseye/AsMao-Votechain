from flask import Flask
from flask_migrate import Migrate
from config import Config
from extensions import db

migrate = Migrate()

def create_app():
    app = Flask(__name__, static_folder='bootstrap', static_url_path='/bootstrap')
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    from routes import main
    app.register_blueprint(main)

    from admin import admin
    app.register_blueprint(admin, url_prefix='/admin')

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)