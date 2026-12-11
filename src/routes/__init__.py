from src.routes.V1.products_routes import products_bp


def register_routes(app):
    app.register_blueprint(products_bp)


