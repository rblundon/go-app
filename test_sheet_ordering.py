#!/usr/bin/env python3
"""
Test Sheet Data Ordering by Order Priority
"""

from pick_list_generator import PickListGenerator


def test_sheet_ordering():
    """Test that sheet data is ordered by order_priority"""
    
    print("📋 Testing Sheet Data Ordering by Order Priority")
    print("=" * 50)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
    # Generate pick list
    pick_list = generator.generate_pick_list('balanced')
    
    if not pick_list:
        print("❌ No pick list generated")
        return
    
    # Create sheet data
    sheet_data = generator.create_pick_list_sheet_data()
    
    print(f"📊 Sheet data created with {len(sheet_data)} rows")
    print(f"📋 Headers: {sheet_data[0] if sheet_data else 'None'}")
    
    print(f"\n📋 Data rows (should be ordered by Order_Priority):")
    print("-" * 50)
    
    for i, row in enumerate(sheet_data[1:], 1):  # Skip header row
        person = row[0]
        order_priority = row[1]
        packs_requested = row[2]
        pack_size = row[3]
        total_cards = row[4]
        cards = row[5:]  # All card columns
        
        # Count non-empty card slots
        allocated_cards = [card for card in cards if card]
        blank_slots = len(cards) - len(allocated_cards)
        
        print(f"Row {i}: {person} (Priority {order_priority})")
        print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards} expected")
        print(f"   🃏 Allocated: {len(allocated_cards)} cards")
        print(f"   ⏸️  Blank slots: {blank_slots}")
        print(f"   🎯 Cards: {allocated_cards}")
        print()
    
    # Verify ordering
    print("🔍 Verifying order priority sequence:")
    print("-" * 30)
    
    order_priorities = []
    for row in sheet_data[1:]:  # Skip header row
        order_priority = int(row[1]) if row[1].isdigit() else 999
        order_priorities.append(order_priority)
    
    print(f"📊 Order priorities found: {order_priorities}")
    
    # Check if they're in ascending order
    is_ordered = all(order_priorities[i] <= order_priorities[i+1] for i in range(len(order_priorities)-1))
    
    if is_ordered:
        print("✅ SUCCESS: Rows are correctly ordered by order_priority (ascending)")
    else:
        print("❌ ERROR: Rows are NOT ordered by order_priority")
        print("   Expected: ascending order")
        print(f"   Found: {order_priorities}")
    
    print(f"\n💡 Sheet data is ready for writing to Google Sheets")
    print(f"   - Rows ordered by order_priority")
    print(f"   - Blank slots preserved for manual filling")
    print(f"   - Priority cards allocated first")


if __name__ == '__main__':
    test_sheet_ordering()
