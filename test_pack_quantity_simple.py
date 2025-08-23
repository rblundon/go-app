#!/usr/bin/env python3
"""
Simple test to demonstrate the Pack Quantity Per Version Rule
"""

from pick_list_generator import PickListGenerator


def test_simple_scenario():
    """Test the pack quantity rule with a simple scenario"""
    
    print("🧪 Simple Pack Quantity Rule Test")
    print("=" * 40)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
    # Set pack size to 1 for simple testing
    pack_size = 1
    
    print(f"📦 Pack size: {pack_size} card per pack")
    print(f"🎯 Rule: Each order gets {pack_size} of each version per pack ordered")
    print("-" * 40)
    
    # Test with a simple order
    test_order = ['test_customer', '1', '2', 'pack', 'yonghoon']  # 2 packs, priority yonghoon
    person, order_priority, packs_requested, order_type, *priorities = test_order
    packs_requested = int(packs_requested)
    total_cards_needed = pack_size * packs_requested
    
    print(f"👤 Test customer: {person}")
    print(f"   📦 {packs_requested} packs × {pack_size} card = {total_cards_needed} total cards")
    print(f"   🎯 Priority: {priorities[0]}")
    
    # Check what they should get
    priority_name = priorities[0]
    print(f"   📋 Expected allocation:")
    print(f"      {packs_requested} × {priority_name} v1")
    print(f"      {packs_requested} × {priority_name} v2") 
    print(f"      {packs_requested} × {priority_name} v3")
    print(f"      Total: {packs_requested * 3} cards")
    
    # Check available inventory
    print(f"\n📊 Available inventory for {priority_name}:")
    available_versions = {}
    for row in generator.inventory_data:
        card_id, set_name, name, version, quantity = row
        if name.lower() == priority_name.lower():
            available_versions[version] = int(quantity)
            print(f"      {card_id}: {quantity} available")
    
    # Calculate what they can get
    total_available = sum(available_versions.values())
    max_per_version = min(packs_requested, min(available_versions.values()) if available_versions else 0)
    
    print(f"\n📈 Analysis:")
    print(f"   Total available: {total_available}")
    print(f"   Requested per version: {packs_requested}")
    print(f"   Max possible per version: {max_per_version}")
    
    if max_per_version >= packs_requested:
        print(f"   ✅ Can fulfill rule completely")
    else:
        print(f"   ⚠️  Limited by inventory - can only get {max_per_version} per version")
    
    print(f"\n🎯 Rule Implementation:")
    print(f"   The system will allocate {max_per_version} of each version")
    print(f"   This ensures each customer gets the same quantity of each version")
    print(f"   (limited by available inventory and pack quantity rule)")


if __name__ == '__main__':
    test_simple_scenario()
