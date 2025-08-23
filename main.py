#!/usr/bin/env python3
"""
Main script that uses the inventory module to read and analyze inventory data
"""

from inventory_module import InventoryReader, read_inventory, analyze_inventory_data


def main():
    """Main function to demonstrate inventory module usage"""
    print("🚀 Inventory Management System")
    print("=" * 50)
    
    # Method 1: Using the InventoryReader class
    print("\n📋 Method 1: Using InventoryReader class")
    print("-" * 30)
    
    # Create an inventory reader instance
    reader = InventoryReader()
    
    # Read the inventory data
    headers, data = reader.read_inventory_tab("Inventory")
    
    if headers and data:
        # Display the data
        reader.display_data(max_rows=10)
        
        # Analyze the inventory
        analysis = reader.analyze_inventory()
        
        # Search for specific items
        print("\n🔍 Searching for 'harin' items:")
        harin_items = reader.search_by_name("harin")
        for item in harin_items:
            print(f"  {item}")
        
        # Get low stock items
        print("\n⚠️ Low stock items (quantity < 5):")
        low_stock = reader.get_low_stock_items(threshold=5)
        for item in low_stock:
            print(f"  {item}")
    
    # Method 2: Using convenience functions
    print("\n📋 Method 2: Using convenience functions")
    print("-" * 30)
    
    # Read inventory using convenience function
    headers2, data2 = read_inventory()
    
    if headers2 and data2:
        print(f"✅ Successfully read {len(data2)} inventory items")
        
        # Analyze using convenience function
        analysis2 = analyze_inventory_data(headers2, data2)
        
        print(f"📊 Analysis results:")
        print(f"  Total items: {analysis2.get('total_items', 0)}")
        print(f"  Total quantity: {analysis2.get('total_quantity', 0)}")
        print(f"  Unique sets: {len(analysis2.get('sets', {}))}")
        print(f"  Unique names: {len(analysis2.get('names', {}))}")
    
    print("\n🎉 Inventory analysis complete!")


def demonstrate_advanced_features():
    """Demonstrate advanced features of the inventory module"""
    print("\n🔧 Advanced Features Demo")
    print("=" * 50)
    
    reader = InventoryReader()
    headers, data = reader.read_inventory_tab()
    
    if not headers or not data:
        print("❌ No data available for advanced features")
        return
    
    # Get all data for processing
    print("\n📊 All inventory data:")
    for i, row in enumerate(data, 1):
        print(f"  {i:2d}. {row}")
    
    # Demonstrate data access
    print(f"\n📋 Headers: {headers}")
    print(f"📝 Total rows: {len(data)}")
    
    # Show data structure
    if data:
        print(f"\n📊 Sample row structure:")
        for i, header in enumerate(headers):
            if i < len(data[0]):
                print(f"  {header}: {data[0][i]}")


if __name__ == '__main__':
    # Run the main functionality
    main()
    
    # Run advanced features demo
    demonstrate_advanced_features()
