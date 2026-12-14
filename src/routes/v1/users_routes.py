
from flask import Blueprint, jsonify, request, g

from src.models.users import Users, Role
from src.utils.auth import token_required, role_required

users_bp = Blueprint('users_v1', __name__, url_prefix='/api/v1')

ASSIGNABLE_ROLES = [Role.ADMIN.value, Role.SELLER.value]
# Funcion que llama lista de usuarios y la retorna en formato JSON
@users_bp.route('/users', methods=['GET'])
@token_required
@role_required(Role.ADMIN)
def get_users():

    users = Users.get_paginated(1, 100)[0]

    return jsonify([{
        'id': user.id,
        'email': user.email,
        'name': user.name,
        'role': user.role,
        'active': user.active
    } for user in users]), 200

# Lista de usuarios con paginacion
@users_bp.route('/users/<int:user_id>', methods=['GET'])
@token_required
@role_required(Role.ADMIN)
def get_user_by_id(user_id):

    user = Users.get_by_id(user_id)

    if not user:
        return jsonify({
            'success': False,
            'message': 'User not found'
        }), 404

    return jsonify({
        'id': user.id,
        'email': user.email,
        'name': user.name,
        'role': user.role,
        'active': user.active
    }), 200

#Funcion para activar un usuario, solo puede ser activado por un ADMIN
@users_bp.route('/users/<int:user_id>/activate', methods=['PUT'])
@token_required
@role_required(Role.ADMIN)
def activate_user(user_id):

    user = Users.get_by_id(user_id)

    if not user:
        return jsonify({
            'success': False,
            'message': 'User not found'
        }), 404

    user.active = 1
    user.update()

    return jsonify({
        'success': True,
        'message': 'User activated successfully',
        'id': user.id,
        'email': user.email,
        'name': user.name,
        'role': user.role,
        'active': user.active
    }), 200


#Funcion para actualizar un usuario, solo puede ser actualizado por un ADMIN
@users_bp.route('/users/<int:user_id>', methods=['PUT'])
@token_required
@role_required(Role.ADMIN)
def update_user(user_id):

    user = Users.get_by_id(user_id)

    if not user:
        return jsonify({
            'success': False,
            'message': 'User not found'
        }), 404

    data = request.get_json(silent=True) or {}

    name = data.get('name')
    email = data.get('email')

    errors = {}

    # Validar nombre
    if not name or not str(name).strip():
        errors['name'] = 'name is required'

    # Validar correo
    if not email or not str(email).strip():
        errors['email'] = 'email is required'
    else:
        email = str(email).strip()

        existing_user = Users.get_by_email(email)

        if existing_user and existing_user.id != user.id:
            errors['email'] = 'email must be unique'

    if errors:
        return jsonify({
            'success': False,
            'message': 'Errors in data validation',
            'validation-errors': errors
        }), 400

    user.name = str(name).strip()
    user.email = email

    user.update()

    return jsonify({
        'success': True,
        'message': 'User updated successfully',
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'active': user.active
    }), 200


@users_bp.route('/users/<int:user_id>/role', methods=['PUT'])
@token_required
@role_required(Role.ADMIN)
def assign_role(user_id):
    """
    NCFC: PUT /api/v1/users/<user_id>/role  (only ADMIN)

    NCFC: Request body:   { "role": "SELLER" }      (or "ADMIN")
    NCFC: Responses:
      200 -> { "id": 2, "email": "...", "name": "...", "role": "SELLER", "active": 1 }
      400 -> { "success": false, "message": "Errors in data validation",
               "validation-errors": { "role": "role must be one of: ADMIN, SELLER" } }
      400 -> { "success": false, "message": "You cannot change your own role" }
      401 -> missing, invalid or expired token (token_required)
      403 -> the user making the request is not ADMIN (role_required)
      404 -> { "success": false, "message": "User not found" }
    """
    user = Users.get_by_id(user_id)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404

 
    if user.id == g.current_user.id:
        return jsonify({'success': False, 'message': 'You cannot change your own role'}), 400


    data = request.get_json(silent=True) or {}
    role = data.get('role')

  
    errors = {}
    if not role:
        errors['role'] = 'role is required'
    else:
     
        role = str(role).strip().upper()
        if role not in ASSIGNABLE_ROLES:
            errors['role'] = 'role must be one of: ADMIN, SELLER'
    if errors:
        return jsonify({'success': False,
                        'message': 'Errors in data validation',
                        'validation-errors': errors}), 400

    user.role = role
    user.update()
    return jsonify({
        'id': user.id,
        'email': user.email,
        'name': user.name,
        'role': user.role,
        'active': user.active
    }), 200
