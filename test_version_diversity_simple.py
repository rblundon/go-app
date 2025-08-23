#!/usr/bin/env python3
"""
Simple test to demonstrate version diversity rule for regular customers
"""

from pick_list_generator import PickListGenerator


def test_version_diversity_simple():
    """Test version diversity rule with a simple scenario"""
    
    print("🧪 Simple Version Diversity Test")
    print("=" * 40)
    
    try:
        # Create generator
        generator = PickListGenerator()
        
        # Load data
        generator.load_data()
        
        # Set a test pack size (5 cards per pack)
        pack_size = 5
        print(f"📦 Test pack size: {pack_size} cards per pack")
        
        # Set up rules engine with only version diversity
        from sorting_rules import create_rules_engine_with_preset
        generator.rules_engine = create_rules_engine_with_preset("balanced")
        
        # Enable only version diversity rule
        generator.rules_engine.enable_rule("Version Diversity for Specific Cards")
        generator.rules_engine.disable_rule("Full Set Optimization")
        generator.rules_engine.disable_rule("Prioritized Person Guarantee")
        
        # Configure version diversity cards
        version_diversity_rule = generator.rules_engine.get_rule("Version Diversity for Specific Cards")
        if version_diversity_rule:
            version_diversity_rule.parameters["version_diversity_cards"] = ["yonghoon"]
            version_diversity_rule.parameters["max_versions_per_card"] = 3
        
        print(f"\n🎯 Rules Configuration:")
        print(f"   Version Diversity: {'✅ Enabled' if generator.should_ensure_version_diversity() else '❌ Disabled'}")
        print(f"   Version Diversity Cards: {generator.get_version_diversity_cards()}")
        print(f"   Max Versions Per Card: {generator.get_max_versions_per_card()}")
        print(f"   Full Set Optimization: {'✅ Enabled' if generator.should_ensure_full_set() else '❌ Disabled'}")
        print(f"   Prioritized Persons: {generator.get_prioritized_persons()}")
        
        # Create inventory lookup
        inventory_lookup = generator.create_inventory_lookup()
        
        # Find yonghoon cards in inventory
        yonghoon_cards = []
        for key, item in inventory_lookup.items():
            if item['name'].lower() == 'yonghoon':
                yonghoon_cards.append(item)
        
        print(f"\n📦 Available Yonghoon Cards:")
        for card in yonghoon_cards:
            print(f"   {card['card_id']} - {card['name']} v{card['version']} - Qty: {card['quantity_available']}")
        
        # Simulate a customer who wants 15 cards (3 packs × 5 cards)
        # This should be enough to get one of each version
        person = "test_customer"
        order_priority = "1"
        packs_requested = 3
        total_cards_needed = pack_size * packs_requested
        priorities = ["yonghoon"]
        
        print(f"\n👤 Simulating Customer: {person}")
        print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards_needed} total cards")
        print(f"   🎯 Priority: {priorities}")
        
        # Process the priority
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
            
            # Apply version diversity rules
            max_versions_per_card = generator.get_max_versions_per_card()
            is_version_diversity_card = priority_name.lower() in [card.lower() for card in generator.get_version_diversity_cards()]
            
            # Track versions allocated for this person
            if priority_name not in versions_allocated_per_person:
                versions_allocated_per_person[priority_name] = set()
            
            print(f"   📋 Processing {priority_name} (Priority {priority_level}):")
            if is_version_diversity_card:
                print(f"      🎨 Version diversity card - will get one of each version (max {max_versions_per_card})")
            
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
                
                # Determine allocation strategy
                if is_version_diversity_card and generator.should_ensure_version_diversity():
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
                    print(f"      ✅ Allocated {needed}x {item['card_id']}")
                    
                    # Update inventory allocation
                    inventory_lookup[key]['quantity_allocated'] += needed
                    cards_allocated += needed
                    versions_allocated_per_person[priority_name].add(version)
        
        print(f"   📊 Total allocated: {cards_allocated}/{total_cards_needed} cards")
        print(f"   🎯 Versions allocated: {versions_allocated_per_person}")
        
        # Show what cards they would get
        allocated_cards = []
        for priority_name, versions in versions_allocated_per_person.items():
            for version in versions:
                for key, item in inventory_lookup.items():
                    if item['name'].lower() == priority_name.lower() and item['version'] == version:
                        allocated_cards.append(item['card_id'])
        
        print(f"   🃏 Cards they would get: {allocated_cards}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    test_version_diversity_simple()
