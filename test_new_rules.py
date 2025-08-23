#!/usr/bin/env python3
"""
Test script to demonstrate the new full set and prioritized person rules
"""

from pick_list_generator import PickListGenerator


def test_new_rules():
    """Test the new full set and prioritized person rules"""
    
    print("🧪 Testing New Rules: Full Set & Prioritized Person")
    print("=" * 55)
    
    try:
        # Create generator
        generator = PickListGenerator()
        
        # Load data
        generator.load_data()
        
        # Set a test pack size (5 cards per pack)
        pack_size = 5
        print(f"📦 Test pack size: {pack_size} cards per pack")
        
        # Set up rules engine with new rules
        from sorting_rules import create_rules_engine_with_preset
        generator.rules_engine = create_rules_engine_with_preset("balanced")
        
        # Enable the new rules
        generator.rules_engine.enable_rule("Full Set Optimization")
        generator.rules_engine.enable_rule("Prioritized Person Guarantee")
        
        # Configure prioritized persons
        prioritized_rule = generator.rules_engine.get_rule("Prioritized Person Guarantee")
        if prioritized_rule:
            prioritized_rule.parameters["prioritized_persons"] = ["weveteez", "valkyrie_trades"]
        
        print(f"\n🎯 New Rules Configuration:")
        print(f"   Full Set Optimization: {'✅ Enabled' if generator.should_ensure_full_set() else '❌ Disabled'}")
        print(f"   Prioritized Persons: {generator.get_prioritized_persons()}")
        print(f"   Max Versions Per Person: {generator.get_max_versions_per_person()}")
        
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
        
        print(f"\n📊 Order Processing with New Rules:")
        print("-" * 50)
        
        # Generate pick list items
        pick_list = []
        
        for score, order_row in orders_with_scores:
            person = order_row[0]
            order_priority = order_row[1]
            packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
            total_cards_needed = pack_size * packs_requested
            
            priorities = generator.parse_order_priorities(order_row)
            is_prioritized = person in generator.get_prioritized_persons()
            
            print(f"\n👤 Processing {person} (Score: {score:.1f})")
            print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards_needed} total cards")
            print(f"   🎯 Priorities: {priorities}")
            print(f"   {'🎯 PRIORITIZED PERSON' if is_prioritized else '👤 Regular Customer'}")
            
            # Process each priority with new rules
            cards_allocated = 0
            versions_allocated_per_person = {}
            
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
                
                # Apply full set and prioritized person rules
                max_versions = generator.get_max_versions_per_person()
                
                # Track versions allocated for this person
                if priority_name not in versions_allocated_per_person:
                    versions_allocated_per_person[priority_name] = set()
                
                print(f"   📋 Processing {priority_name} (Priority {priority_level}):")
                
                # Allocate from matching items
                for key, item, available_qty in matching_items:
                    if cards_allocated >= total_cards_needed:
                        break
                    
                    version = item['version']
                    card_name = item['name']
                    
                    # Check version limits
                    if max_versions > 0 and len(versions_allocated_per_person[priority_name]) >= max_versions:
                        if version in versions_allocated_per_person[priority_name]:
                            print(f"      ⏭️  Skip {card_name} v{version} (already have this version)")
                            continue
                        else:
                            print(f"      ⏹️  Stop {priority_name} (reached max versions: {max_versions})")
                            break
                    
                    # For prioritized persons, try to get one of each version
                    if is_prioritized and generator.should_ensure_full_set():
                        if version not in versions_allocated_per_person[priority_name]:
                            needed = 1  # Take exactly one of each version
                            print(f"      🎯 Prioritized: Take 1x {card_name} v{version} (ensuring version diversity)")
                        else:
                            print(f"      ⏭️  Skip {card_name} v{version} (already have this version)")
                            continue
                    else:
                        needed = min(total_cards_needed - cards_allocated, available_qty)
                        print(f"      📦 Regular: Take {needed}x {card_name} v{version}")
                    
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
                            notes=f"Priority {priority_level}: {priority_name} (Version {version})"
                        )
                        
                        pick_list.append(pick_item)
                        
                        # Update inventory allocation
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
                        versions_allocated_per_person[priority_name].add(version)
                        
                        # Add special notes for prioritized persons
                        if is_prioritized:
                            pick_item.notes += " [PRIORITIZED]"
                        
                        print(f"      ✅ Allocated {needed}x {item['card_id']}")
            
            print(f"   📊 Total allocated: {cards_allocated}/{total_cards_needed} cards")
            print(f"   🎯 Versions per person: {versions_allocated_per_person}")
        
        # Set the pick list and display summary
        generator.pick_list = pick_list
        generator.display_pick_list_summary()
        
        # Show the clean sheet format
        print(f"\n📋 Clean Pick List with New Rules:")
        print("=" * 50)
        
        sheet_data = generator.create_pick_list_sheet_data()
        
        # Display the sheet data in a formatted way
        for i, row in enumerate(sheet_data):
            if i == 0:  # Headers
                print("Headers:")
                print("  " + " | ".join(f"{cell:<15}" for cell in row[:5]))  # Show first 5 columns
                print("  Card columns: " + ", ".join(row[5:10]))  # Show first few card columns
                print("-" * 80)
            else:  # Data rows
                person = row[0]
                order_priority = row[1]
                packs = row[2]
                pack_size_val = row[3]
                total_cards = row[4]
                cards = [card for card in row[5:] if card]  # Only non-empty cards
                
                print(f"👤 {person} (Order Priority {order_priority})")
                print(f"   📦 {packs} packs × {pack_size_val} = {total_cards} cards")
                print(f"   🃏 Cards: {cards}")
                print()
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    test_new_rules()
