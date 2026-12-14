<<<<<<< HEAD
from flask import Flask
from src.models import Base, engine
from src.models.categories import Categories
from src.models.products import Products
from src.models.clients import Clients
from src.models.invoices import Invoices
from src.models.invoice_details import InvoiceDetails
from src.routes import register_routes
app=Flask(__name__)
register_routes(app)
# Development key only. Configure a strong secret through environment variables in production.
app.config['JWT_SECRET_KEY']='facturapp-adso-25t4-dev-secret-key-change-me'
Base.metadata.create_all(engine)
@app.route('/')
def health(): return {'success':True,'message':'API is running'}
if __name__=='__main__': app.run(debug=True)
=======
print ("Hola mundo")
>>>>>>> 2ec35e01323156b8d978626440293edd99ae2b5c
