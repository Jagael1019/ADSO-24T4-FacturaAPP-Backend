from flask import Blueprint, jsonify, request
from src.models.clients import Clients
from src.models.users import Role
from src.utils.auth import token_required, role_required


clients_bp=Blueprint('clients_v1',__name__,url_prefix='/api/v1')
ALLOWED_DOCUMENT_TYPES=('CC','NIT','CE')
def serialize(c): return {'id':c.id,'document_type':c.document_type,'document_number':c.document_number,'name':c.name,'email':c.email,'phone':c.phone,'address':c.address,'active':c.active}
def errors_response(errors): return jsonify({'success':False,'message':'Errors in data validation','validation-errors':errors}),400
@clients_bp.route('/clients',methods=['GET'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)

#Consultar Clientes, se puede consultar por ID o listar todos los clientes con paginacion
def get_clients():
    page=request.args.get('page',1,type=int); per_page=request.args.get('per_page',3,type=int)
    if page<1 or per_page<1: return errors_response({'page':'page and per_page must be greater than 0'})
    rows,total=Clients.get_paginated(page,per_page); pages=(total+per_page-1)//per_page
    return jsonify({'data':[serialize(c) for c in rows],'meta':{'page':page,'per_page':per_page,'total_pages':pages,'total_clients':total,'has_next':page<pages,'has_prev':page>1}}),200
@clients_bp.route('/clients/<int:client_id>',methods=['GET'])
@token_required
@role_required(Role.ADMIN,Role.SELLER)

#cONSULTA CLIENTE POR ID

def get_client(client_id):
    c=Clients.get_by_id(client_id)
    return (jsonify(serialize(c)),200) if c else (jsonify({'success':False,'message':'Client not found'}),404)


#Crea Cliente
@clients_bp.route('/clients',methods=['POST'])
@token_required
@role_required(Role.ADMIN)

def post_client():
    data=request.get_json(silent=True) or {}; e={}

    Document_type=data.get('document_type'); number=data.get('document_number'); name=data.get('name'); email=data.get('email'); phone=data.get('phone'); address=data.get('address')
    if not Document_type: e['document_type']='document_type is required'
    elif Document_type not in ALLOWED_DOCUMENT_TYPES: e['document_type']='document_type must be one of: CC, NIT, CE'
    if not number: e['document_number']='document_number is required'
    elif Clients.get_by_document_number(number): e['document_number']='document_number must be unique'
    if not name: e['name']='name is required'
    if email is not None and '@' not in str(email): e['email']='email is not valid'
    # Backlog examples include null email/address for CE; these fields are nullable.
    if e: return errors_response(e)
    new_client=Clients(Document_type,number,name,email,phone,address); new_client.save(); return jsonify(serialize(new_client)),201




@clients_bp.route('/clients/<int:client_id>',methods=['PUT'])
@token_required
@role_required(Role.ADMIN)


#Actualizacion de Cliente
def put_client(client_id):
    c=Clients.get_by_id(client_id)
    if not c: return jsonify({'success':False,'message':'Client not found'}),404
    data=request.get_json(silent=True) or {}; e={}
    for field in ('document_type','document_number','name','email','phone','address','active'):
        if field not in data: continue
        value=data[field]
        if field=='document_type' and value not in ALLOWED_DOCUMENT_TYPES: e[field]='document_type must be one of: CC, NIT, CE'
        elif field=='document_number' and not value: e[field]='document_number is required'
        elif field=='document_number' and value!=c.document_number and Clients.get_by_document_number(value): e[field]='document_number must be unique'
        elif field=='name' and not value: e[field]='name is required'
        elif field=='email' and value is not None and '@' not in str(value): e[field]='email is not valid'

        #Desactivar o activar un cliente
        
        elif field=='active' and value not in (0,1): e[field]='active must be 0 or 1'
    if e: return errors_response(e)
    for field in ('document_type','document_number','name','email','phone','address','active'):
        if field in data: setattr(c,field,data[field])
    c.update(); return jsonify(serialize(c)),200
