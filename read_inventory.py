#!/usr/bin/env python3
"""
Script to read the Inventory tab from the Google Spreadsheet
"""

from google_sheets_manager import GoogleSheetsManager


def read_inventory_tab():
    """Read the Inventory tab and return data as array with headers"""
    
    # Your spreadsheet ID
    spreadsheet_id = "1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ"
    
    print("📖 Reading Inventory tab from spreadsheet...")
    print(f"📊 Spreadsheet ID: {spreadsheet_id}")
    
    try:
        # Initialize the manager
        sheets_manager = GoogleSheetsManager()
        print("✅ Successfully authenticated!")
        
        # Read the Inventory tab
        print("\n🔍 Reading 'Inventory' tab...")
        data = sheets_manager.read_sheet(spreadsheet_id, 'Inventory!A1:Z1000')  # Read up to 1000 rows
        
        if not data:
            print("❌ No data found in Inventory tab")
            return None, None
        
        print(f"📊 Found {len(data)} rows of data")
        
        # Separate headers and data
        headers = data[0]  # First row is headers
        inventory_data = data[1:]  # Rest of the rows are data
        
        print(f"📋 Headers: {headers}")
        print(f"📝 Data rows: {len(inventory_data)}")
        
        # Display the data
        print("\n📊 Inventory Data:")
        print("-" * 80)
        
        # Print headers
        print(" | ".join(f"{header:<15}" for header in headers))
        print("-" * 80)
        
        # Print first 10 rows of data
        for i, row in enumerate(inventory_data[:10], 1):
            # Pad each cell to 15 characters for alignment
            formatted_row = " | ".join(f"{str(cell):<15}" for cell in row)
            print(f"{formatted_row}")
        
        if len(inventory_data) > 10:
            print(f"... and {len(inventory_data) - 10} more rows")
        
        print("-" * 80)
        
        # Return the data as arrays
        return headers, inventory_data
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None, None


def analyze_inventory(headers, inventory_data):
    """Analyze the inventory data"""
    if not headers or not inventory_data:
        print("❌ No data to analyze")
        return
    
    print("\n📈 Inventory Analysis:")
    print("=" * 50)
    
    # Find column indices for common fields
    header_dict = {header.lower(): i for i, header in enumerate(headers)}
    
    # Count total items
    print(f"📦 Total items: {len(inventory_data)}")
    
    # If there's a quantity column, sum it up
    quantity_col = None
    for key in ['quantity', 'qty', 'amount', 'count']:
        if key in header_dict:
            quantity_col = header_dict[key]
            break
    
    if quantity_col is not None:
        try:
            total_quantity = sum(
                float(row[quantity_col]) if row[quantity_col] and str(row[quantity_col]).replace('.', '').isdigit() else 0 
                for row in inventory_data
            )
            print(f"📊 Total quantity: {total_quantity}")
        except (ValueError, IndexError):
            print("📊 Could not calculate total quantity")
    
    # If there's a category column, show distribution
    category_col = None
    for key in ['category', 'type', 'group', 'class']:
        if key in header_dict:
            category_col = header_dict[key]
            break
    
    if category_col is not None:
        categories = {}
        for row in inventory_data:
            if len(row) > category_col and row[category_col]:
                category = str(row[category_col])
                categories[category] = categories.get(category, 0) + 1
        
        print(f"\n📂 Categories ({len(categories)} total):")
        for category, count in sorted(categories.items()):
            print(f"  {category}: {count} items")


def main():
    """Main function to read and analyze inventory"""
    print("🚀 Inventory Reader")
    print("=" * 50)
    
    # Read the inventory data
    headers, inventory_data = read_inventory_tab()
    
    if headers and inventory_data:
        # Analyze the data
        analyze_inventory(headers, inventory_data)
        
        print(f"\n🎉 Successfully read {len(inventory_data)} inventory items!")
        print(f"📋 Headers: {headers}")
        
        # Return the data for further use
        return headers, inventory_data
    else:
        print("❌ Failed to read inventory data")
        return None, None


if __name__ == '__main__':
    headers, data = main()
