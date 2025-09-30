









#!/usr/bin/env python3
"""
Test script to demonstrate the remaining slot filling logic
"""

from pick_list_generator import PickListGenerator


def test_remaining_slots():
    """Test the remaining slot filling logic"""
    
    print("🧪 Testing Remaining Slot Filling Logic")
    print("=" * 50)
    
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
        
        # Enable rules
        generator.rules_engine.enable_rule("Version Diversity for Specific Cards")
        generator.rules_engine.enable_rule("Full Set Optimization")
        generator.rules_engine.enable_rule("Prioritized Person Guarantee")
        
        # Configure version diversity cards
        version_diversity_rule = generator.rules_engine.get_rule("Version Diversity for Specific Cards")
        if version_diversity_rule:
            version_diversity_rule.parameters["version_diversity_cards"] = ["yonghoon", "kanghyun", "giuk", "harin", "dongmyeong"]
        
        # Configure prioritized persons
        prioritized_rule = generator.rules_engine.get_rule("Prioritized Person Guarantee")
        if prioritized_rule:
            prioritized_rule.parameters["prioritized_persons"] = ["weveteez", "valkyrie_trades"]
        
        print(f"\n🎯 Rules Configuration:")
        print(f"   Version Diversity: {'✅ Enabled' if generator.should_ensure_version_diversity() else '❌ Disabled'}")
        print(f"   Full Set Optimization: {'✅ Enabled' if generator.should_ensure_full_set() else '❌ Disabled'}")
        print(f"   Prioritized Persons: {generator.get_prioritized_persons()}")
        
        # Get unique card names
        unique_names = generator.get_unique_card_names()
        full_set_cards_needed = generator.get_full_set_cards_needed()
        
        print(f"\n🎵 Band Members (Unique Card Names):")
        for name in unique_names:
            print(f"   - {name}")
        print(f"📊 Total unique members: {len(unique_names)}")
        print(f"📦 Cards needed for full set: {full_set_cards_needed} (one of each version of each member)")
        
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
        
        print(f"\n📊 Order Processing with Remaining Slot Filling:")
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
            
            # Check if full_set is requested and if customer has enough packs
            full_set_requested = generator.should_process_full_set(priorities)
            full_set_cards_needed = generator.get_full_set_cards_needed()
            
            if full_set_requested:
                print(f"   🎵 Full Set requested - needs {full_set_cards_needed} cards for complete band")
                if total_cards_needed < full_set_cards_needed:
                    print(f"   ⚠️  Warning: Customer requested {total_cards_needed} cards but full set needs {full_set_cards_needed}")
                else:
                    print(f"   ✅ Customer has enough cards ({total_cards_needed} >= {full_set_cards_needed})")
            
            # Process each priority with new rules
            cards_allocated = 0
            versions_allocated_per_person = {}
            
            # First pass: Process all priorities in order
            for priority_level, priority_name in enumerate(priorities, 1):
                if cards_allocated >= total_cards_needed:
                    break
                
                # Special handling for full_set priority
                if priority_name.lower() == "full_set":
                    print(f"   📋 Processing {priority_name} (Priority {priority_level}):")
                    if total_cards_needed >= full_set_cards_needed:
                        # Get one of each version of each unique card name
                        print(f"      🎵 Full Set: Getting one of each version of each band member ({full_set_cards_needed} total)")
                        
                        for card_name in unique_names:
                            if cards_allocated >= total_cards_needed:
                                break
                            
                            # Find all available versions of this card
                            versions_found = set()
                            for key, item in inventory_lookup.items():
                                if item['name'].lower() == card_name.lower():
                                    available_qty = item['quantity_available'] - item['quantity_allocated']
                                    if available_qty > 0:
                                        version = item['version']
                                        if version not in versions_found:
                                            # Create pick list item for full set
                                            from sorting_rules import PickListItem
                                            pick_item = PickListItem(
                                                order_person=person,
                                                order_date=order_priority,
                                                packs_requested=packs_requested,
                                                pack_size=pack_size,
                                                total_cards_needed=total_cards_needed,
                                                card_id=item['card_id'],
                                                card_name=item['name'],
                                                card_version=item['version'],
                                                quantity_needed=1,
                                                quantity_available=available_qty,
                                                quantity_allocated=1,
                                                priority_level=priority_level,
                                                notes=f"Priority {priority_level}: {priority_name} - {card_name} (Version {item['version']})"
                                            )
                                            
                                            pick_list.append(pick_item)
                                            
                                            # Update inventory allocation
                                            inventory_lookup[key]['quantity_allocated'] += 1
                                            cards_allocated += 1
                                            versions_found.add(version)
                                            
                                            # Add special notes
                                            if is_prioritized:
                                                pick_item.notes += " [PRIORITIZED]"
                                            pick_item.notes += " [FULL_SET]"
                                            
                                            print(f"      ✅ Allocated 1x {item['card_id']} for full set")
                            
                            if not versions_found:
                                print(f"      ⚠️  No available {card_name} cards for full set")
                    else:
                        print(f"      ⚠️  Not enough cards requested for full set ({total_cards_needed} < {full_set_cards_needed})")
                    continue  # Skip regular processing for full_set
                
                # Regular priority processing (existing logic)
                # Look for matching inventory items
                matching_items = []
                for key, item in inventory_lookup.items():
                    if item['name'].lower() == priority_name.lower():
                        available_qty = item['quantity_available'] - item['quantity_allocated']
                        if available_qty > 0:
                            matching_items.append((key, item, available_qty))
                
                matching_items.sort(key=lambda x: x[1]['version'])
                
                # Apply all rules
                max_versions_per_person = generator.get_max_versions_per_person()
                max_versions_per_card = generator.get_max_versions_per_card()
                is_version_diversity_card = priority_name.lower() in [card.lower() for card in generator.get_version_diversity_cards()]
                
                # Track versions allocated for this person
                if priority_name not in versions_allocated_per_person:
                    versions_allocated_per_person[priority_name] = set()
                
                print(f"   📋 Processing {priority_name} (Priority {priority_level}):")
                if is_version_diversity_card:
                    print(f"      🎨 Version diversity card - will get one of each version")
                
                # Allocate from matching items
                for key, item, available_qty in matching_items:
                    if cards_allocated >= total_cards_needed:
                        break
                    
                    version = item['version']
                    card_name = item['name']
                    
                    # For version diversity cards, skip version limits and get all available versions
                    if is_version_diversity_card:
                        # Only check if we already have this specific version
                        if version in versions_allocated_per_person[priority_name]:
                            print(f"      ⏭️  Skip {card_name} v{version} (already have this version)")
                            continue
                        # Don't break - continue to get all versions
                    else:
                        # Check version limits for person (only for non-version diversity cards)
                        if max_versions_per_person > 0 and len(versions_allocated_per_person[priority_name]) >= max_versions_per_person:
                            if version in versions_allocated_per_person[priority_name]:
                                print(f"      ⏭️  Skip {card_name} v{version} (already have this version)")
                                continue
                            else:
                                print(f"      ⏹️  Stop {priority_name} (reached max versions per person: {max_versions_per_person})")
                                break
                    
                    # Determine allocation strategy
                    if is_prioritized and generator.should_ensure_full_set():
                        if version not in versions_allocated_per_person[priority_name]:
                            needed = 1  # Take exactly one of each version
                            print(f"      🎯 Prioritized: Take 1x {card_name} v{version} (ensuring version diversity)")
                        else:
                            print(f"      ⏭️  Skip {card_name} v{version} (already have this version)")
                            continue
                    elif is_version_diversity_card and generator.should_ensure_version_diversity():
                        if version not in versions_allocated_per_person[priority_name]:
                            needed = 1  # Take exactly one of each version
                            print(f"      🎨 Version Diversity: Take 1x {card_name} v{version} (ensuring all versions)")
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
                            order_date=order_priority,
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
                        
                        # Add special notes
                        if is_prioritized:
                            pick_item.notes += " [PRIORITIZED]"
                        elif is_version_diversity_card:
                            pick_item.notes += " [VERSION_DIVERSITY]"
                        
                        print(f"      ✅ Allocated {needed}x {item['card_id']}")
            
            print(f"   📊 Total allocated after priorities: {cards_allocated}/{total_cards_needed} cards")
            print(f"   🎯 Versions per person: {versions_allocated_per_person}")
            
            # Second pass: Fill remaining slots with any available cards, minimizing duplicates
            if cards_allocated < total_cards_needed:
                remaining_slots = total_cards_needed - cards_allocated
                print(f"   🔄 Filling remaining {remaining_slots} slots with available cards...")
                
                # Get all available inventory items sorted by name and version
                available_items = []
                for key, item in inventory_lookup.items():
                    available_qty = item['quantity_available'] - item['quantity_allocated']
                    if available_qty > 0:
                        available_items.append((key, item, available_qty))
                
                # Sort by name and version for consistent allocation
                available_items.sort(key=lambda x: (x[1]['name'], x[1]['version']))
                
                # Track cards allocated to this person to minimize duplicates
                cards_allocated_to_person = set()
                
                for key, item, available_qty in available_items:
                    if cards_allocated >= total_cards_needed:
                        break
                    
                    card_id = item['card_id']
                    
                    # Skip if we already have this card (minimize duplicates)
                    if card_id in cards_allocated_to_person:
                        continue
                    
                    # Take one of this card
                    needed = min(1, available_qty)
                    
                    if needed > 0:
                        # Create pick list item for remaining slot
                        from sorting_rules import PickListItem
                        pick_item = PickListItem(
                            order_person=person,
                            order_date=order_priority,
                            packs_requested=packs_requested,
                            pack_size=pack_size,
                            total_cards_needed=total_cards_needed,
                            card_id=item['card_id'],
                            card_name=item['name'],
                            card_version=item['version'],
                            quantity_needed=needed,
                            quantity_available=available_qty,
                            quantity_allocated=needed,
                            priority_level=0,  # No priority level for remaining slots
                            notes=f"Remaining slot fill: {item['name']} (Version {item['version']})"
                        )
                        
                        pick_list.append(pick_item)
                        
                        # Update inventory allocation
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
                        cards_allocated_to_person.add(card_id)
                        
                        # Add special notes
                        if is_prioritized:
                            pick_item.notes += " [PRIORITIZED]"
                        pick_item.notes += " [REMAINING_SLOT]"
                        
                        print(f"      ✅ Filled remaining slot with 1x {item['card_id']}")
                
                if cards_allocated < total_cards_needed:
                    unfilled_slots = total_cards_needed - cards_allocated
                    print(f"      ⚠️  Could not fill {unfilled_slots} slots - insufficient inventory")
            
            print(f"   📊 Final total allocated: {cards_allocated}/{total_cards_needed} cards")
        
        # Set the pick list and display summary
        generator.pick_list = pick_list
        generator.display_pick_list_summary()
        
        # Show the clean sheet format
        print(f"\n📋 Clean Pick List with Remaining Slot Filling:")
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
    test_remaining_slots()
