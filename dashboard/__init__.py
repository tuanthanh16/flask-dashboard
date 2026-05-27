from flask import Flask 
from .databse import db
from .routes.auth import auth
from .routes.main import main
from .commands import create_products, create_orders, test_query

def create_app():
    app = Flask(__name__)

    app.config.from_prefixed_env()
    db.init_app(app)

    app.register_blueprint(auth)
    app.register_blueprint(main)

    # add commands
    app.cli.add_command(create_products)
    app.cli.add_command(create_orders)
    app.cli.add_command(test_query)

    return app