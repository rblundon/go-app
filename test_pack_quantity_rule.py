#!/usr/bin/env python3
"""
Test the Pack Quantity Per Version Rule
"""

from pick_list_generator import PickListGenerator


def test_pack_quantity_rule():
    """Test the new pack quantity per version rule"""
    
    print("🧪 Testing Pack Quantity Per Version Rule")
    print("=" * 50)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
    # Set pack size to 3 for testing
    pack_size = 3
    
    print(f"📦 Pack size: {pack_size} cards per pack")
    print(f"📊 Inventory summary:")
    
    # Show inventory
    for row in generator.inventory_data:
        card_id, set_name, name, version, quantity = row
        print(f"   {card_id}: {quantity} available")
    
    print(f"\n📋 Order summary:")
    for row in generator.order_data:
        person, order_priority, packs_requested, order_type, *priorities = row
        print(f"   {person} (Priority {order_priority}): {packs_requested} packs, priorities: {priorities}")
    
    print(f"\n🎯 Testing rule: Each order gets {pack_size} of each version per pack ordered")
    print("-" * 50)
    
    # Test with a simple scenario - focus on one customer
    test_person = "wonpilbelievesinyou"
    test_order = None
    
    for row in generator.order_data:
        if row[0] == test_person:
            test_order = row
            break
    
    if test_order:
        person, order_priority, packs_requested, order_type, *priorities = test_order
        packs_requested = int(packs_requested)
        total_cards_needed = pack_size * packs_requested
        
        print(f"\n👤 Testing {person}:")
        print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards_needed} total cards")
        print(f"   🎯 Priorities: {priorities}")
        
        # Check what they should get based on the new rule
        for priority in priorities:
            if priority and priority.lower() != 'full_set':
                print(f"   📋 For priority '{priority}': should get {packs_requested} of each version")
                print(f"      Expected: {packs_requested} × v1, {packs_requested} × v2, {packs_requested} × v3")
                
                # Check available inventory for this card
                available_versions = {}
                for row in generator.inventory_data:
                    card_id, set_name, name, version, quantity = row
                    if name.lower() == priority.lower():
                        available_versions[version] = int(quantity)
                
                print(f"      Available: {available_versions}")
                
                # Calculate what they can actually get
                total_possible = sum(available_versions.values())
                print(f"      Total available: {total_possible}")
                
                if total_possible >= packs_requested * 3:  # 3 versions
                    print(f"      ✅ Can fulfill rule: {packs_requested} of each version")
                else:
                    print(f"      ⚠️  Cannot fulfill rule: limited by inventory")
                    max_per_version = min(packs_requested, min(available_versions.values()) if available_versions else 0)
                    print(f"      📊 Best possible: {max_per_version} of each version")


if __name__ == '__main__':
    test_pack_quantity_rule()
