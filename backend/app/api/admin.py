from flask import request, jsonify
from app.models.user import User
from app.models.account import Account, Transaction
from app import db
from . import api_bp
from .account import admin_required

@api_bp.route('/admin/credit', methods=['POST'])
@admin_required
def credit_account(current_user):
    data = request.get_json()
    username = data.get('username')
    amount = data.get('amount')
    description = data.get('description')

    if not all([username, amount]):
        return jsonify({'message': 'Missing required fields'}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'message': 'User not found'}), 404

    account = Account.query.filter_by(user_id=user.id).first()
    account.balance += float(amount)

    transaction = Transaction(
        account_id=account.id,
        type='credit',
        amount=float(amount),
        description=description
    )
    db.session.add(transaction)
    db.session.commit()

    return jsonify({'message': 'Account credited successfully'}), 200

@api_bp.route('/admin/debit', methods=['POST'])
@admin_required
def debit_account(current_user):
    data = request.get_json()
    username = data.get('username')
    amount = data.get('amount')
    description = data.get('description')

    if not all([username, amount]):
        return jsonify({'message': 'Missing required fields'}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'message': 'User not found'}), 404

    account = Account.query.filter_by(user_id=user.id).first()
    if account.balance < float(amount):
        return jsonify({'message': 'Insufficient funds'}), 400

    account.balance -= float(amount)

    transaction = Transaction(
        account_id=account.id,
        type='debit',
        amount=float(amount),
        description=description
    )
    db.session.add(transaction)
    db.session.commit()

    return jsonify({'message': 'Account debited successfully'}), 200