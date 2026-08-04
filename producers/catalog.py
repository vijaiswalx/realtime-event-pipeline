"""Shared product catalog for realistic demo events."""

from __future__ import annotations

PRODUCTS: list[dict] = [
    {"product_id": "prod_001", "category": "electronics", "unit_price": 79.99, "name": "Wireless Earbuds"},
    {"product_id": "prod_002", "category": "electronics", "unit_price": 129.00, "name": "USB-C Hub"},
    {"product_id": "prod_003", "category": "home", "unit_price": 45.50, "name": "Desk Lamp"},
    {"product_id": "prod_004", "category": "home", "unit_price": 89.00, "name": "Storage Bin Set"},
    {"product_id": "prod_005", "category": "apparel", "unit_price": 34.99, "name": "Crew Tee"},
    {"product_id": "prod_006", "category": "apparel", "unit_price": 68.00, "name": "Runner Jacket"},
    {"product_id": "prod_007", "category": "sports", "unit_price": 54.25, "name": "Yoga Mat"},
    {"product_id": "prod_008", "category": "sports", "unit_price": 119.99, "name": "Dumbbell Pair"},
    {"product_id": "prod_009", "category": "books", "unit_price": 18.99, "name": "Data Pipelines 101"},
    {"product_id": "prod_010", "category": "books", "unit_price": 24.50, "name": "Streaming Systems"},
]

NUM_USERS = 200
