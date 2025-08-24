#!/usr/bin/env python3
"""
Debug script to check harin card availability for mochi
"""

from pick_list_generator import PickListGenerator

def main():
    print("🔍 Debugging harin card availability for mochi...")
    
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
    
    # Load orders
    orders_data = generator.sheets_manager.read_sheet(
        generator.spreadsheet_id, 
        "Orders"
    )
    
    if not orders_data or len(orders_data) < 2:
        print("❌ No orders data found")
        return
    
    # Parse orders
    order_data = []
    for row in orders_data[1:]:  # Skip header
        if len(row) >= 4:
            person = row[0]
            order_priority = row[1]
            packs_requested = int(row[2]) if row[2].isdigit() else 0
            priorities = row[3].split(',') if row[3] else []
            
            order_data.append({
                'person': person,
                'order_priority': order_priority,
                'packs_requested': packs_requested,
                'priorities': [p.strip() for p in priorities]
            })
    
    print(f"📋 Total orders: {len(order_data)}")
    
    # Find mochi's order
    mochi_order = None
    for order in order_data:
        if order['person'].lower() == 'mochi':
            mochi_order = order
            break
    
    if not mochi_order:
        print("❌ Mochi's order not found")
        return
    
    print(f"\n👤 Mochi's order:")
    print(f"   Priority: {mochi_order['order_priority']}")
    print(f"   Packs requested: {mochi_order['packs_requested']}")
    print(f"   Priorities: {mochi_order['priorities']}")
    
    # Simulate priority allocation to see what gets allocated
    print(f"\n🎯 Simulating priority allocation...")
    
    # Track what gets allocated to other customers first
    allocated_cards = {}
    
    # Process orders in priority order
    sorted_orders = sorted(order_data, key=lambda x: int(x['order_priority']))
    
    for order in sorted_orders:
        if order['person'].lower() == 'mochi':
            continue  # Skip mochi for now
        
        person = order['person']
        priorities = order['priorities']
        
        print(f"\n👤 Processing {person} (Priority {order['order_priority']})")
        print(f"   Priorities: {priorities}")
        
        # Check if they have harin in priorities
        if 'harin' in [p.lower() for p in priorities]:
            print(f"   ⚠️  {person} has harin in priorities!")
            
            # Allocate harin cards to this person
            for card_id, item in harin_cards.items():
                if item['quantity_available'] > 0:
                    allocated = min(3, item['quantity_available'])  # Assume they get up to 3
                    item['quantity_available'] -= allocated
                    item['quantity_allocated'] += allocated
                    
                    if card_id not in allocated_cards:
                        allocated_cards[card_id] = 0
                    allocated_cards[card_id] += allocated
                    
                    print(f"   ✅ Allocated {allocated}x {card_id} to {person}")
    
    # Now check what's left for mochi
    print(f"\n🎯 Remaining harin cards for mochi:")
    remaining_harin = {k: v for k, v in harin_cards.items() if v['quantity_available'] > 0}
    
    if remaining_harin:
        for card_id, item in remaining_harin.items():
            print(f"   {card_id}: {item['quantity_available']} available")
    else:
        print("   ❌ No harin cards available for mochi!")
        print("   📊 All harin cards were allocated to:")
        for card_id, allocated in allocated_cards.items():
            print(f"      {card_id}: {allocated} allocated")

if __name__ == '__main__':
    main()
