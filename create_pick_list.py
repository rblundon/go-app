#!/usr/bin/env python3
"""
Simple script to create and populate the Pick_List sheet
"""

from pick_list_generator import PickListGenerator


def create_and_populate_pick_list():
    """Create the Pick_List sheet and populate it"""
    
    print("🚀 Creating Pick List")
    print("=" * 30)
    
    try:
        # Create generator
        generator = PickListGenerator()
        
        # Generate pick list
        pick_list = generator.generate_pick_list("balanced")
        
        if pick_list:
            # Get the sheet data
            sheet_data = generator.create_pick_list_sheet_data()
            
            # Ask if user wants to write to sheet
            write_to_sheet = input("\n💾 Write pick list to spreadsheet? (y/n): ").strip().lower()
            
            if write_to_sheet == 'y':
                # First, try to create a new sheet by writing to it
                # This will create the sheet if it doesn't exist
                print("📝 Creating Pick_List sheet...")
                
                # Write the data - this should create the sheet
                success = generator.sheets_manager.write_sheet(
                    generator.spreadsheet_id,
                    'Pick_List!A1',
                    sheet_data
                )
                
                if not success:
                    # If that fails, try appending to create the sheet
                    print("📝 Trying alternative method...")
                    success = generator.sheets_manager.append_to_sheet(
                        generator.spreadsheet_id,
                        'Pick_List!A1',
                        sheet_data
                    )
                
                if success:
                    print("✅ Pick list created successfully!")
                    generator.display_pick_list_summary()
                    
                    print(f"\n🔗 View your pick list at:")
                    print(f"https://docs.google.com/spreadsheets/d/{generator.spreadsheet_id}")
                else:
                    print("❌ Failed to create pick list sheet")
                    print("💡 You may need to manually create a 'Pick_List' sheet first")
            else:
                print("📊 Pick list generated but not written to spreadsheet")
                generator.display_pick_list_summary()
                
                # Display the data that would be written
                print("\n📊 Clean Pick List Data:")
                print("=" * 50)
                
                for i, row in enumerate(sheet_data):
                    if i == 0:  # Headers
                        print("📋 Headers:")
                        print("  " + " | ".join(f"{cell:<20}" for cell in row[:5]))  # Show first 5 columns
                        print("  Card columns: " + ", ".join(row[5:10]))  # Show first few card columns
                        print("-" * 80)
                    else:  # Data rows
                        person = row[0]
                        order_priority = row[1]
                        packs = row[2]
                        pack_size = row[3]
                        total_cards = row[4]
                        cards = [card for card in row[5:] if card]  # Only non-empty cards
                        
                        print(f"👤 {person} (Order Priority {order_priority})")
                        print(f"   📦 {packs} packs × {pack_size} cards = {total_cards} total")
                        print(f"   🃏 Cards: {cards}")
                        print()
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    create_and_populate_pick_list()
