from flask import Blueprint, jsonify, request
from src.models.invoice_details import InvoiceDetails
from src.models.invoices import Invoices
from src.models.products import Products
from src.models import session
from src.models.users import Role
from src.utils.auth import token_required, role_required
invoice_details_bp=Blueprint('invoice_details_v1',__name__,url_prefix='/api/v1')



def serialize(d): return {'id':d.id,'invoice_id':d.invoice_id,'product_id':d.product_id,'quantity':d.quantity,'unit_price':d.unit_price,'subtotal':d.subtotal}
def fail(m,s): return jsonify({'success':False,'message':m}),s
def err(e): return jsonify({'success':False,'message':'Errors in data validation','validation-errors':e}),400

# REGLA: No se pueden agregar, modificar o eliminar detalles de una factura que esté completada o cancelada.
def get_open_invoice(invoice_id):
    invoice=Invoices.get_by_id(invoice_id)
    if not invoice: return None,fail('Invoice not found',404)
    if invoice.active==0: return None,fail('Invoice is cancelled and cannot be modified',409)
    if invoice.completed: return None,fail('Invoice is completed and cannot be modified',409)
    return invoice,None
@invoice_details_bp.route('/invoices/<int:invoice_id>/details',methods=['POST'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)
def add_detail(invoice_id):
    invoice,response=get_open_invoice(invoice_id)
    if response: return response
    data=request.get_json(silent=True) or {}; e={}; pid=data.get('product_id'); quantity=data.get('quantity')

    # REGLA: No se puede agregar un producto inexistente, inactivo o con stock insuficiente a una factura.
    product=Products.get_by_id(pid) if pid is not None else None
    if pid is None: e['product_id']='product_id is required'
    elif not product: e['product_id']='product_id does not exist'
    
    # REGLA: La cantidad deber ser numérica y mayor que cero, y no puede superar el stock disponible del producto.
    
    try:
        if quantity is None: e['quantity']='quantity is required'
        else:
            quantity=float(quantity)
            if quantity<=0: e['quantity']='quantity must be greater than 0'
    except (TypeError,ValueError): e['quantity']='quantity must be a number'


    #REGLA: No se puede agregar un producto con cantidad mayor al stock disponible.
    if product and isinstance(quantity,float) and quantity>0 and product.stock<quantity: e['quantity']=f'not enough stock, available: {product.stock}'
    if e: return err(e)

    #REGLA: Si el producto ya está en la factura, se acumulan las cantidades y se actualiza el subtotal; si no, se crea un nuevo detalle.
    detail=InvoiceDetails.get_by_invoice_product(invoice_id,pid)
    if detail:
        detail.quantity=round(detail.quantity+quantity,2); detail.subtotal=round(detail.quantity*detail.unit_price,2)
    else:
        detail=InvoiceDetails(invoice_id,pid,quantity,product.price); session.add(detail)

    #REGLA: Al agregar un producto, disminuye el inventario y aumenta el total de la factura.

    product.stock=round(product.stock-quantity,2); invoice.total=round(invoice.total+quantity*product.price,2)
    session.commit(); return jsonify(serialize(detail)),201
@invoice_details_bp.route('/invoices/<int:invoice_id>/details',methods=['GET'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)
def list_details(invoice_id):
    invoice=Invoices.get_by_id(invoice_id)
    if not invoice: return fail('Invoice not found',404)
    details=InvoiceDetails.get_by_invoice(invoice_id)
    return jsonify({'invoice_id':invoice_id,'total':invoice.total,'data':[serialize(d) for d in details]}),200
@invoice_details_bp.route('/invoices/<int:invoice_id>/details/<int:detail_id>',methods=['PUT'])
@token_required
@role_required(Role.ADMIN)
def update_detail(invoice_id,detail_id):
    invoice,response=get_open_invoice(invoice_id)
    if response: return response
    detail=InvoiceDetails.get_by_id(detail_id)
    if not detail or detail.invoice_id!=invoice_id: return fail('Invoice detail not found',404)
    data=request.get_json(silent=True) or {}; quantity=data.get('quantity'); e={}
    try:
        if quantity is None: e['quantity']='quantity is required'
        else:
            quantity=float(quantity)
            if quantity<=0: e['quantity']='quantity must be greater than 0'
    except (TypeError,ValueError): e['quantity']='quantity must be a number'
    product=Products.get_by_id(detail.product_id); difference=quantity-detail.quantity if isinstance(quantity,float) and quantity>0 else 0
    if product and difference>product.stock: e['quantity']=f'not enough stock, available: {product.stock}'
    if e: return err(e)


    #REGLA: Al actualizar o eliminar un detalle, se ajusta el inventario del producto y el total de la factura.

    product.stock=round(product.stock-difference,2); invoice.total=round(invoice.total+difference*detail.unit_price,2)
    detail.quantity=quantity; detail.subtotal=round(quantity*detail.unit_price,2)
    session.commit(); return jsonify(serialize(detail)),200
@invoice_details_bp.route('/invoices/<int:invoice_id>/details/<int:detail_id>',methods=['DELETE'])
@token_required
@role_required(Role.ADMIN)

#Eliminar un detalle de factura
def delete_detail(invoice_id,detail_id):
    invoice,response=get_open_invoice(invoice_id)
    if response: return response
    detail=InvoiceDetails.get_by_id(detail_id)
    if not detail or detail.invoice_id!=invoice_id: return fail('Invoice detail not found',404)


    product=Products.get_by_id(detail.product_id)
    if product: product.stock=round(product.stock+detail.quantity,2)
    invoice.total=round(invoice.total-detail.subtotal,2); session.delete(detail); session.commit()
    return jsonify({'success':True,'message':'Invoice detail deleted'}),200
