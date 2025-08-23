#!/usr/bin/env python3
"""
Test script to demonstrate the new pack size logic
"""

from pick_list_generator import PickListGenerator


def test_pack_logic():
    """Test the pack size logic with a predefined pack size"""
    
    print("🧪 Testing Pack Size Logic")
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
        
        # Process orders with the new logic
        print(f"\n📊 Processing orders with pack size logic:")
        print("-" * 50)
        
        # Calculate scores for orders and sort them
        rule_weights = {rule.name: rule.weight for rule in generator.rules_engine.get_enabled_rules()}
        orders_with_scores = []
        
        for order_row in generator.order_data:
            if len(order_row) >= 4:
                score = generator.calculate_order_score(order_row, rule_weights)
                orders_with_scores.append((score, order_row))
        
        orders_with_scores.sort(key=lambda x: x[0], reverse=True)
        
        # Process each order
        for score, order_row in orders_with_scores:
            person = order_row[0]
            order_date = order_row[1]
            packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
            total_cards_needed = pack_size * packs_requested
            
            priorities = generator.parse_order_priorities(order_row)
            
            print(f"\n👤 {person} (Score: {score:.1f})")
            print(f"   📅 Order Date: {order_date}")
            print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards_needed} total cards")
            print(f"   🎯 Priorities: {priorities}")
            
            # Simulate allocation
            cards_allocated = 0
            for priority_level, priority_name in enumerate(priorities, 1):
                if cards_allocated >= total_cards_needed:
                    break
                
                # Find matching inventory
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
                        print(f"   ✅ Allocate {needed}x {item['name']} v{item['version']} (Priority {priority_level})")
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
            
            if cards_allocated < total_cards_needed:
                print(f"   ⚠️  Only {cards_allocated}/{total_cards_needed} cards allocated")
            else:
                print(f"   ✅ Fully allocated {cards_allocated}/{total_cards_needed} cards")
        
        print(f"\n📊 Summary:")
        print(f"   Pack size: {pack_size} cards per pack")
        print(f"   Orders processed: {len(orders_with_scores)}")
        
        # Show example calculations
        print(f"\n📋 Example Calculations:")
        for _, order_row in orders_with_scores[:2]:  # Show first 2 orders
            person = order_row[0]
            packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
            total_cards = pack_size * packs_requested
            print(f"   {person}: {packs_requested} packs × {pack_size} = {total_cards} cards")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    test_pack_logic()
