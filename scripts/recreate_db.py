#!/usr/bin/env python3
"""
Script to recreate the database with new schema including password fields
"""

import os
from app.db import engine
from app.models import Base

def recreate_database():
    """Drop and recreate all tables"""
    print("Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    
    print("Creating all tables...")
    Base.metadata.create_all(bind=engine)
    
    print("Database recreated successfully!")

if __name__ == "__main__":
    # Remove existing database file
    db_file = "ecommerce_cart.db"
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"Removed existing database file: {db_file}")
    
    recreate_database() 