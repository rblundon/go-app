#!/usr/bin/env python3
"""
Test script to demonstrate the new clean pick list format
"""

from pick_list_generator import PickListGenerator


def test_clean_pick_list():
    """Test the clean pick list format with a predefined pack size"""
    
    print("🧪 Testing Clean Pick List Format")
    print("=" * 40)
    
    try:
        # Create generator
        generator = PickListGenerator()
        
        # Load data
        generator.load_data()
        
        # Set a test pack size (5 cards per pack)
        pack_size = 5
        print(f"📦 Test pack size: {pack_size} cards per pack")
        
        # Set up rules engine
        from sorting_rules import create_rules_engine_with_preset
        generator.rules_engine = create_rules_engine_with_preset("balanced")
        
        # Create inventory lookup
        inventory_lookup = generator.create_inventory_lookup()
        
        # Calculate scores for orders and sort them
        rule_weights = {rule.name: rule.weight for rule in generator.rules_engine.get_enabled_rules()}
        orders_with_scores = []
        
        for order_row in generator.order_data:
            if len(order_row) >= 4:
                score = generator.calculate_order_score(order_row, rule_weights)
                orders_with_scores.append((score, order_row))
        
        orders_with_scores.sort(key=lambda x: x[0], reverse=True)
        
        # Generate pick list items
        pick_list = []
        
        for score, order_row in orders_with_scores:
            person = order_row[0]
            order_priority = order_row[1]
            packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
            total_cards_needed = pack_size * packs_requested
            
            priorities = generator.parse_order_priorities(order_row)
            
            print(f"\n👤 Processing {person} (Score: {score:.1f})")
            print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards_needed} total cards")
            
            # Process each priority
            cards_allocated = 0
            for priority_level, priority_name in enumerate(priorities, 1):
                if cards_allocated >= total_cards_needed:
                    break
                
                # Look for matching inventory items
                matching_items = []
                for key, item in inventory_lookup.items():
                    if item['name'].lower() == priority_name.lower():
                        available_qty = item['quantity_available'] - item['quantity_allocated']
                        if available_qty > 0:
                            matching_items.append((key, item, available_qty))
                
                matching_items.sort(key=lambda x: x[1]['version'])
                
                # Allocate from matching items
                for key, item, available_qty in matching_items:
                    if cards_allocated >= total_cards_needed:
                        break
                    
                    needed = min(total_cards_needed - cards_allocated, available_qty)
                    
                    if needed > 0:
                        # Create pick list item
                        from sorting_rules import PickListItem
                        pick_item = PickListItem(
                            order_person=person,
                            order_date=order_priority,  # Using order_priority as order_date field
                            packs_requested=packs_requested,
                            pack_size=pack_size,
                            total_cards_needed=total_cards_needed,
                            card_id=item['card_id'],
                            card_name=item['name'],
                            card_version=item['version'],
                            quantity_needed=needed,
                            quantity_available=available_qty,
                            quantity_allocated=needed,
                            priority_level=priority_level,
                            notes=f"Priority {priority_level}: {priority_name}"
                        )
                        
                        pick_list.append(pick_item)
                        
                        # Update inventory allocation
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
                        
                        print(f"   ✅ Allocated {needed}x {item['card_id']} (Priority {priority_level})")
            
            if cards_allocated < total_cards_needed:
                print(f"   ⚠️  Only allocated {cards_allocated}/{total_cards_needed} cards")
            else:
                print(f"   ✅ Fully allocated {cards_allocated}/{total_cards_needed} cards")
        
        # Set the pick list and display summary
        generator.pick_list = pick_list
        generator.display_pick_list_summary()
        
        # Show the clean sheet format
        print(f"\n📋 Clean Pick List Format:")
        print("=" * 50)
        
        sheet_data = generator.create_pick_list_sheet_data()
        
        # Display the sheet data in a formatted way
        for i, row in enumerate(sheet_data):
            if i == 0:  # Headers
                print("Headers:")
                print("  " + " | ".join(f"{cell:<15}" for cell in row))
                print("-" * 80)
            else:  # Data rows
                person = row[0]
                order_priority = row[1]
                packs = row[2]
                pack_size_val = row[3]
                total_cards = row[4]
                cards = row[5:]  # Card IDs
                
                print(f"Row {i}: {person} (Order Priority {order_priority})")
                print(f"  Packs: {packs} × {pack_size_val} = {total_cards} cards")
                print(f"  Cards: {[card for card in cards if card]}")
                print()
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    test_clean_pick_list()
