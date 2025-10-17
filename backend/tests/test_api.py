import unittest
import json
from app import create_app, db
from app.models.user import User
from app.models.account import Account

class APITestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_and_login(self):
        # Register a new user
        res = self.client.post(
            '/api/register',
            data=json.dumps({'username': 'testuser', 'email': 'test@example.com', 'password': 'password'}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 201)

        # Log in with the new user
        res = self.client.post(
            '/api/login',
            data=json.dumps({'username': 'testuser', 'password': 'password'}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn('token', res.get_json())

    def test_get_account(self):
        # Register and log in a new user
        self.client.post(
            '/api/register',
            data=json.dumps({'username': 'testuser', 'email': 'test@example.com', 'password': 'password'}),
            content_type='application/json'
        )
        res = self.client.post(
            '/api/login',
            data=json.dumps({'username': 'testuser', 'password': 'password'}),
            content_type='application/json'
        )
        token = res.get_json()['token']

        # Get account information
        res = self.client.get(
            '/api/account',
            headers={'x-access-token': token}
        )
        self.assertEqual(res.status_code, 200)
        account_data = res.get_json()
        self.assertEqual(account_data['username'], 'testuser')
        self.assertIn('btc_address', account_data)
        self.assertIn('eth_address', account_data)
        self.assertIn('ltc_address', account_data)

    def test_admin_features(self):
        with self.app.app_context():
            # Register an admin user
            admin_user = User(username='admin', email='admin@example.com', role='admin')
            admin_user.set_password('password')
            db.session.add(admin_user)
            db.session.commit()

        # Log in as the admin
        res = self.client.post(
            '/api/login',
            data=json.dumps({'username': 'admin', 'password': 'password'}),
            content_type='application/json'
        )
        token = res.get_json()['token']

        # Register a regular user
        self.client.post(
            '/api/register',
            data=json.dumps({'username': 'testuser', 'email': 'test@example.com', 'password': 'password'}),
            content_type='application/json'
        )

        # Credit the user's account
        res = self.client.post(
            '/api/admin/credit',
            headers={'x-access-token': token},
            data=json.dumps({'username': 'testuser', 'amount': 100.0, 'description': 'Initial deposit'}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)

        # Debit the user's account
        res = self.client.post(
            '/api/admin/debit',
            headers={'x-access-token': token},
            data=json.dumps({'username': 'testuser', 'amount': 50.0, 'description': 'Withdrawal'}),
            content_type='application/json'
        )
        self.assertEqual(res.status_code, 200)

if __name__ == '__main__':
    unittest.main()