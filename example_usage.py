#!/usr/bin/env python3
"""
Example usage of the GoogleSheetsManager class
"""

from google_sheets_manager import GoogleSheetsManager


def example_basic_operations():
    """Example of basic read/write operations"""
    print("=== Basic Operations Example ===")
    
    try:
        # Initialize the manager
        sheets_manager = GoogleSheetsManager()
        
        # Create a new spreadsheet
        spreadsheet_id = sheets_manager.create_sheet("Example Spreadsheet")
        
        if not spreadsheet_id:
            print("Failed to create spreadsheet")
            return
        
        # Write some data
        data = [
            ['Product', 'Price', 'Category', 'In Stock'],
            ['Laptop', 999.99, 'Electronics', 'Yes'],
            ['Mouse', 29.99, 'Electronics', 'Yes'],
            ['Desk', 199.99, 'Furniture', 'No'],
            ['Chair', 149.99, 'Furniture', 'Yes']
        ]
        
        success = sheets_manager.write_sheet(spreadsheet_id, 'Sheet1!A1', data)
        
        if success:
            print("✅ Data written successfully!")
            
            # Read the data back
            read_data = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:D5')
            print("\n📊 Data from spreadsheet:")
            for row in read_data:
                print(f"  {row}")
        
        return spreadsheet_id
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def example_append_data(spreadsheet_id):
    """Example of appending data to existing sheet"""
    print("\n=== Append Data Example ===")
    
    try:
        sheets_manager = GoogleSheetsManager()
        
        # Append new products
        new_products = [
            ['Monitor', 299.99, 'Electronics', 'Yes'],
            ['Keyboard', 79.99, 'Electronics', 'No'],
            ['Table', 89.99, 'Furniture', 'Yes']
        ]
        
        success = sheets_manager.append_to_sheet(spreadsheet_id, 'Sheet1!A:A', new_products)
        
        if success:
            print("✅ New data appended successfully!")
            
            # Read all data to see the result
            all_data = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:D8')
            print("\n📊 Updated data:")
            for row in all_data:
                print(f"  {row}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_sheet_info(spreadsheet_id):
    """Example of getting sheet information"""
    print("\n=== Sheet Information Example ===")
    
    try:
        sheets_manager = GoogleSheetsManager()
        
        info = sheets_manager.get_sheet_info(spreadsheet_id)
        
        if info:
            print(f"📋 Sheet Title: {info['title']}")
            print(f"📄 Sheets: {', '.join(info['sheets'])}")
            print(f"🆔 Spreadsheet ID: {info['spreadsheetId']}")
            print(f"🔗 URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_read_specific_range(spreadsheet_id):
    """Example of reading specific ranges"""
    print("\n=== Read Specific Range Example ===")
    
    try:
        sheets_manager = GoogleSheetsManager()
        
        # Read only headers
        headers = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:D1')
        print("📋 Headers:")
        for row in headers:
            print(f"  {row}")
        
        # Read only electronics products
        electronics = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A2:D4')
        print("\n🖥️ Electronics products:")
        for row in electronics:
            print(f"  {row}")
        
        # Read only prices
        prices = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!B1:B8')
        print("\n💰 Prices:")
        for row in prices:
            print(f"  {row[0] if row else 'N/A'}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run all examples"""
    print("🚀 Google Sheets Manager - Example Usage")
    print("=" * 50)
    
    # Run basic operations
    spreadsheet_id = example_basic_operations()
    
    if spreadsheet_id:
        # Run other examples
        example_append_data(spreadsheet_id)
        example_sheet_info(spreadsheet_id)
        example_read_specific_range(spreadsheet_id)
        
        print(f"\n🎉 All examples completed!")
        print(f"📊 View your spreadsheet at: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
    else:
        print("❌ Failed to create spreadsheet. Please check your credentials.")


if __name__ == '__main__':
    main()
