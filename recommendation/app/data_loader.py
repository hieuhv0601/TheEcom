# app/utils.py

import requests

BASE_URL = "http://localhost:9999"

def load_products():
    resp = requests.get(f"{BASE_URL}/products")
    return resp.json()

def load_categories():
    resp = requests.get(f"{BASE_URL}/categories")
    return resp.json()

def load_ratings():
    resp = requests.get(f"{BASE_URL}/ratings")
    return resp.json()

def load_cart():
    resp = requests.get(f"{BASE_URL}/shoppingCart")
    return resp.json()

def get_category_name(category_id, categories):
    for c in categories:
        if str(c['id']) == str(category_id):
            return c['name']
    return "Unknown"
