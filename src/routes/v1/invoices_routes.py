from flask import Blueprint, jsonify, request, g
from src.models.invoices import Invoices
from src.models.invoice_details import InvoiceDetails
from src.models.clients import Clients
from src.models.products import Products
from src.models.users import Users, Role
from src.models import session
from src.utils.auth import token_required, role_required
from datetime import datetime

invoices_bp=Blueprint('invoices_v1',__name__,url_prefix='/api/v1')


def serialize(i): return {'id':i.id,'client_id':i.client_id,'user_id':i.user_id,'date':i.date.isoformat() if i.date else None,'total':i.total,'completed':bool(i.completed),'active':i.active}
def err(e): return jsonify({'success':False,'message':'Errors in data validation','validation-errors':e}),400
def fail(message,status): return jsonify({'success':False,'message':message}),status
def validate_refs(data, current_user=None, creating=False):
    errors={}; cid=data.get('client_id'); uid=data.get('user_id')
    if creating and cid is None: errors['client_id']='client_id is required'
    if cid is not None:
        client=Clients.get_by_id(cid)
        if not client: errors['client_id']='client_id does not exist'
        elif client.active!=1: errors['client_id']='client must be active'
    if creating and uid is None: errors['user_id']='user_id is required'
    if uid is not None:
        user=Users.get_by_id(uid)
        if not user: errors['user_id']='user_id does not exist'
        else:
            if user.active!=1: errors['user_id']='user must be active'
            if user.role!=Role.SELLER.value: errors['user_id']='user must have SELLER role'
        if current_user is not None and current_user.role==Role.SELLER.value and uid!=current_user.id:
            errors['user_id']='SELLER can only create invoices with their own user_id'
    return errors

#
@invoices_bp.route('/invoices',methods=['POST'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)

#Creacion de factura
def post_invoice():
    data=request.get_json(silent=True) or {}; uid=data.get('user_id')
    if g.current_user.role==Role.SELLER.value: uid=g.current_user.id; data=dict(data,user_id=uid)
    e=validate_refs(data,g.current_user,True)
    if e: return err(e)
    invoice=Invoices(data['client_id'],uid); invoice.save(); return jsonify(serialize(invoice)),201
@invoices_bp.route('/invoices',methods=['GET'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)

#Consulta de facturas
def get_invoices():
    page=request.args.get('page',1,type=int); per_page=request.args.get('per_page',3,type=int)
    if page<1 or per_page<1: return err({'page':'page and per_page must be greater than 0'})
    #Recibe los parametros de paginacion y llama al modelo
    rows,total=Invoices.get_paginated(page,per_page); pages=(total+per_page-1)//per_page
    return jsonify({'data':[serialize(i) for i in rows],'meta':{'page':page,'per_page':per_page,'total_pages':pages,'total_invoices':total,'has_next':page<pages,'has_prev':page>1}}),200
@invoices_bp.route('/invoices/<int:invoice_id>',methods=['GET'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)


#Consulta de factura por ID
def get_invoice(invoice_id):
    i=Invoices.get_by_id(invoice_id); return (jsonify(serialize(i)),200) if i else fail('Invoice not found',404)
@invoices_bp.route('/invoices/<int:invoice_id>',methods=['PUT'])
@token_required
@role_required(Role.ADMIN)



#Actualizacion de factura
def put_invoice(invoice_id):
    i=Invoices.get_by_id(invoice_id)
    if not i: return fail('Invoice not found',404)
    if i.active==0: return fail('Invoice is cancelled and cannot be modified',409)
    if i.completed: return fail('Invoice is completed and cannot be modified',409)
    data=request.get_json(silent=True) or {}; e=validate_refs(data,None,False)
    if e: return err(e)
    if 'client_id' in data: i.client_id=data['client_id']
    if 'user_id' in data: i.user_id=data['user_id']
    i.update(); return jsonify(serialize(i)),200
@invoices_bp.route('/invoices/<int:invoice_id>/complete',methods=['PUT'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)

#Completar una factura
def complete_invoice(invoice_id):
    i=Invoices.get_by_id(invoice_id)
    if not i: return fail('Invoice not found',404)
    if i.active==0: return fail('Invoice is cancelled and cannot be modified',409)
    if i.completed: return fail('Invoice is already completed',409)

    #Verifica que la factura tenga detalles antes de marcarla como completada
    
    if not InvoiceDetails.get_by_invoice(invoice_id): return fail('Invoice has no details and cannot be completed',409)
    i.completed=True; i.update(); return jsonify(serialize(i)),200
@invoices_bp.route('/invoices/<int:invoice_id>',methods=['DELETE'])
@token_required
@role_required(Role.ADMIN)

#Cancelar una factura
def cancel_invoice(invoice_id):
    i=Invoices.get_by_id(invoice_id)
    if not i: return fail('Invoice not found',404)
    if i.active==0: return fail('Invoice is already cancelled',409)
    for detail in InvoiceDetails.get_by_invoice(invoice_id):
        product=Products.get_by_id(detail.product_id)
        if product: product.stock=round(product.stock+detail.quantity,2)
    i.active=0; i.update(); return jsonify(serialize(i)),200
