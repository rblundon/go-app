#!/usr/bin/env python3
"""
Debug script to check what cards are available during random assignment phase
"""

from pick_list_generator import PickListGenerator

def main():
    print("🔍 Debugging random assignment phase...")
    
    # Create generator
    generator = PickListGenerator()
    generator.pack_size = 3
    
    # Generate pick list up to the random assignment phase
    print("📊 Loading inventory and orders...")
    
    # Load inventory
    inventory_data = generator.sheets_manager.read_sheet(
        generator.spreadsheet_id, 
        "Inventory"
    )
    
    if not inventory_data or len(inventory_data) < 2:
        print("❌ No inventory data found")
        return
    
    # Parse inventory
    inventory_lookup = {}
    for row in inventory_data[1:]:  # Skip header
        if len(row) >= 5:
            card_id = row[0]
            set_name = row[1]
            card_name = row[2]
            version = row[3]
            quantity = int(row[4]) if row[4].isdigit() else 0
            
            inventory_lookup[card_id] = {
                'card_id': card_id,
                'set_name': set_name,
                'name': card_name,
                'version': version,
                'quantity_available': quantity,
                'quantity_allocated': 0
            }
    
    print(f"📦 Total inventory items: {len(inventory_lookup)}")
    
    # Show all harin cards in inventory
    print("\n🎯 Harin cards in inventory:")
    harin_cards = {k: v for k, v in inventory_lookup.items() if v['name'].lower() == 'harin'}
    for card_id, item in harin_cards.items():
        print(f"   {card_id}: {item['quantity_available']} available")
    
    # Simulate priority allocation to see what gets consumed
    print(f"\n🎯 Simulating priority allocation...")
    
    # Track what gets allocated to other customers first
    allocated_cards = {}
    
    # Process orders in priority order (simplified)
    # monet (Priority 1) - full_set
    # koral (Priority 2) - full_set
    # wonpilbelievesinyou (Priority 3) - yonghoon
    # mochi (Priority 4) - harin
    # valkyrie_trades (Priority 5) - harin + full_set
    # weveteez (Priority 6) - full_set + others
    
    # Allocate harin cards to full_set customers
    full_set_customers = ['monet', 'koral', 'weveteez']
    for customer in full_set_customers:
        print(f"\n👤 Processing {customer} (full_set)")
        for card_id, item in harin_cards.items():
            if item['quantity_available'] > 0:
                allocated = min(1, item['quantity_available'])  # full_set gets 1 of each version
                item['quantity_available'] -= allocated
                item['quantity_allocated'] += allocated
                
                if card_id not in allocated_cards:
                    allocated_cards[card_id] = 0
                allocated_cards[card_id] += allocated
                
                print(f"   ✅ Allocated {allocated}x {card_id} to {customer}")
    
    # Allocate harin cards to priority customers
    priority_customers = ['mochi', 'valkyrie_trades']
    for customer in priority_customers:
        print(f"\n👤 Processing {customer} (harin priority)")
        for card_id, item in harin_cards.items():
            if item['quantity_available'] > 0:
                allocated = min(1, item['quantity_available'])  # priority gets 1 of each version
                item['quantity_available'] -= allocated
                item['quantity_allocated'] += allocated
                
                if card_id not in allocated_cards:
                    allocated_cards[card_id] = 0
                allocated_cards[card_id] += allocated
                
                print(f"   ✅ Allocated {allocated}x {card_id} to {customer}")
    
    # Now check what's left for random assignment
    print(f"\n🎯 Remaining harin cards for random assignment:")
    remaining_harin = {k: v for k, v in harin_cards.items() if v['quantity_available'] > 0}
    
    if remaining_harin:
        for card_id, item in remaining_harin.items():
            print(f"   {card_id}: {item['quantity_available']} available")
    else:
        print("   ❌ No harin cards available for random assignment!")
        print("   📊 All harin cards were allocated to:")
        for card_id, allocated in allocated_cards.items():
            print(f"      {card_id}: {allocated} allocated")
    
    # Check if wonpilbelievesinyou got harin cards in random assignment
    print(f"\n🎯 Checking if wonpilbelievesinyou got harin cards:")
    print("   From the output, wonpilbelievesinyou got:")
    print("   ✅ ivtradingcard-harin-1 (slot 3/12)")
    print("   ✅ ivtradingcard-harin-3 (slot 4/12)")
    print("   This means harin cards WERE available during random assignment!")
    print("   But mochi (who has harin priority) didn't get any.")
    print("   This suggests the scoring system is not working correctly.")

if __name__ == '__main__':
    main()
