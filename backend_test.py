#!/usr/bin/env python3
"""
ABBA Plenitud Backend API Testing Suite
Tests all endpoints including authentication, products, categories, and users
"""

import requests
import sys
import json
from datetime import datetime

class ABBAPlenitudAPITester:
    def __init__(self, base_url="https://shop-admin-catalog.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_resources = {
            'categories': [],
            'products': [],
            'users': []
        }

    def log_result(self, test_name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {test_name} - PASSED {details}")
        else:
            print(f"❌ {test_name} - FAILED {details}")

    def make_request(self, method, endpoint, data=None, expected_status=200):
        """Make HTTP request with proper headers"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            response_data = {}
            
            try:
                response_data = response.json()
            except:
                response_data = {"raw_response": response.text}

            return success, response_data, response.status_code

        except Exception as e:
            print(f"❌ Request failed: {str(e)}")
            return False, {"error": str(e)}, 0

    def test_root_endpoint(self):
        """Test API root endpoint"""
        success, data, status = self.make_request('GET', '')
        self.log_result("API Root Endpoint", success, f"Status: {status}")
        return success

    def test_admin_login(self):
        """Test admin login with credentials admin/admin123"""
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        success, data, status = self.make_request('POST', 'auth/login', login_data)
        
        if success and 'access_token' in data:
            self.token = data['access_token']
            self.log_result("Admin Login", True, f"Token received, User: {data.get('user', {}).get('username')}")
            return True
        else:
            self.log_result("Admin Login", False, f"Status: {status}, Response: {data}")
            return False

    def test_get_me(self):
        """Test getting current user info"""
        success, data, status = self.make_request('GET', 'auth/me')
        self.log_result("Get Current User", success, f"User: {data.get('username', 'N/A')}")
        return success

    def test_create_category(self):
        """Test creating a new category"""
        category_data = {
            "name": f"Test Category {datetime.now().strftime('%H%M%S')}",
            "description": "Test category for automated testing"
        }
        
        success, data, status = self.make_request('POST', 'categories', category_data, 201)
        
        if success and 'id' in data:
            self.created_resources['categories'].append(data['id'])
            self.log_result("Create Category", True, f"ID: {data['id']}")
            return data['id']
        else:
            self.log_result("Create Category", False, f"Status: {status}")
            return None

    def test_get_categories(self):
        """Test getting all categories"""
        success, data, status = self.make_request('GET', 'categories')
        self.log_result("Get Categories", success, f"Count: {len(data) if isinstance(data, list) else 'N/A'}")
        return success

    def test_create_product(self, category_id=None):
        """Test creating a new product"""
        product_data = {
            "name": f"Test Product {datetime.now().strftime('%H%M%S')}",
            "description": "Test product for automated testing",
            "price": 99.99,
            "image_url": "https://images.unsplash.com/photo-1644329099968-615bd5631d9a?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDF8MHwxfHNlYXJjaHwxfHxjZXJhbWljJTIwdmFzZSUyMHNhZ2UlMjBncmVlbiUyMG1pbmltYWxpc3R8ZW58MHx8fHwxNzY4MzE3NjYzfDA&ixlib=rb-4.1.0&q=85",
            "category_id": category_id,
            "variants": [
                {"design": "Classic", "size": "Medium", "color": "Sage Green"},
                {"design": "Modern", "size": "Large", "color": "Gold"}
            ]
        }
        
        success, data, status = self.make_request('POST', 'products', product_data, 201)
        
        if success and 'id' in data:
            self.created_resources['products'].append(data['id'])
            self.log_result("Create Product", True, f"ID: {data['id']}")
            return data['id']
        else:
            self.log_result("Create Product", False, f"Status: {status}")
            return None

    def test_get_products(self):
        """Test getting all products"""
        success, data, status = self.make_request('GET', 'products')
        self.log_result("Get Products", success, f"Count: {len(data) if isinstance(data, list) else 'N/A'}")
        return success

    def test_search_products(self):
        """Test product search functionality"""
        success, data, status = self.make_request('GET', 'products?search=Test')
        self.log_result("Search Products", success, f"Results: {len(data) if isinstance(data, list) else 'N/A'}")
        return success

    def test_filter_products_by_category(self, category_id):
        """Test filtering products by category"""
        if not category_id:
            self.log_result("Filter Products by Category", False, "No category ID provided")
            return False
            
        success, data, status = self.make_request('GET', f'products?category_id={category_id}')
        self.log_result("Filter Products by Category", success, f"Results: {len(data) if isinstance(data, list) else 'N/A'}")
        return success

    def test_update_product(self, product_id):
        """Test updating a product"""
        if not product_id:
            self.log_result("Update Product", False, "No product ID provided")
            return False
            
        update_data = {
            "name": f"Updated Test Product {datetime.now().strftime('%H%M%S')}",
            "description": "Updated test product description",
            "price": 149.99,
            "image_url": "https://images.unsplash.com/photo-1644329099968-615bd5631d9a?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDF8MHwxfHNlYXJjaHwxfHxjZXJhbWljJTIwdmFzZSUyMHNhZ2UlMjBncmVlbiUyMG1pbmltYWxpc3R8ZW58MHx8fHwxNzY4MzE3NjYzfDA&ixlib=rb-4.1.0&q=85",
            "variants": []
        }
        
        success, data, status = self.make_request('PUT', f'products/{product_id}', update_data)
        self.log_result("Update Product", success, f"Status: {status}")
        return success

    def test_get_single_product(self, product_id):
        """Test getting a single product"""
        if not product_id:
            self.log_result("Get Single Product", False, "No product ID provided")
            return False
            
        success, data, status = self.make_request('GET', f'products/{product_id}')
        self.log_result("Get Single Product", success, f"Product: {data.get('name', 'N/A')}")
        return success

    def test_create_user(self):
        """Test creating a new user (admin only)"""
        user_data = {
            "username": f"testuser_{datetime.now().strftime('%H%M%S')}",
            "password": "testpass123",
            "role": "editor"
        }
        
        success, data, status = self.make_request('POST', 'auth/register', user_data, 201)
        
        if success and 'id' in data:
            self.created_resources['users'].append(data['id'])
            self.log_result("Create User", True, f"ID: {data['id']}")
            return data['id']
        else:
            self.log_result("Create User", False, f"Status: {status}")
            return None

    def test_get_users(self):
        """Test getting all users (admin only)"""
        success, data, status = self.make_request('GET', 'users')
        self.log_result("Get Users", success, f"Count: {len(data) if isinstance(data, list) else 'N/A'}")
        return success

    def cleanup_resources(self):
        """Clean up created test resources"""
        print("\n🧹 Cleaning up test resources...")
        
        # Delete test products
        for product_id in self.created_resources['products']:
            success, _, status = self.make_request('DELETE', f'products/{product_id}')
            print(f"   Product {product_id}: {'✅' if success else '❌'}")
        
        # Delete test categories
        for category_id in self.created_resources['categories']:
            success, _, status = self.make_request('DELETE', f'categories/{category_id}')
            print(f"   Category {category_id}: {'✅' if success else '❌'}")
        
        # Delete test users
        for user_id in self.created_resources['users']:
            success, _, status = self.make_request('DELETE', f'users/{user_id}')
            print(f"   User {user_id}: {'✅' if success else '❌'}")

    def run_all_tests(self):
        """Run complete test suite"""
        print("🚀 Starting ABBA Plenitud API Tests")
        print(f"📍 Testing endpoint: {self.base_url}")
        print("=" * 60)

        # Basic connectivity
        if not self.test_root_endpoint():
            print("❌ Cannot connect to API. Stopping tests.")
            return False

        # Authentication tests
        if not self.test_admin_login():
            print("❌ Admin login failed. Stopping tests.")
            return False

        self.test_get_me()

        # Category tests
        category_id = self.test_create_category()
        self.test_get_categories()

        # Product tests
        product_id = self.test_create_product(category_id)
        self.test_get_products()
        self.test_search_products()
        
        if category_id:
            self.test_filter_products_by_category(category_id)
        
        if product_id:
            self.test_update_product(product_id)
            self.test_get_single_product(product_id)

        # User management tests (admin only)
        self.test_create_user()
        self.test_get_users()

        # Cleanup
        self.cleanup_resources()

        # Results
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"📈 Success Rate: {success_rate:.1f}%")
        
        return self.tests_passed == self.tests_run

def main():
    tester = ABBAPlenitudAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())