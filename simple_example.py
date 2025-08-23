#!/usr/bin/env python3
"""
Simple example of using the inventory module
"""

from inventory_module import InventoryReader


def simple_inventory_check():
    """Simple inventory check example"""
    
    # Create reader and get data
    reader = InventoryReader()
    headers, data = reader.read_inventory_tab()
    
    if not headers or not data:
        print("❌ Could not read inventory data")
        return
    
    print(f"📊 Inventory Summary:")
    print(f"  Total items: {len(data)}")
    
    # Get total quantity
    total_qty = sum(float(row[4]) for row in data if row[4] and str(row[4]).isdigit())
    print(f"  Total quantity: {total_qty}")
    
    # Show low stock items
    low_stock = reader.get_low_stock_items(threshold=4)
    print(f"  Low stock items (< 4): {len(low_stock)}")
    
    # Show all harin items
    harin_items = reader.search_by_name("harin")
    print(f"  Harin items: {len(harin_items)}")


if __name__ == '__main__':
    simple_inventory_check()
