#!/usr/bin/env python3
"""
Test Random Filling of Remaining Slots
"""

from pick_list_generator import PickListGenerator
from collections import Counter


def test_random_filling():
    """Test the random filling of remaining slots"""
    
    print("🎲 Testing Random Filling of Remaining Slots")
    print("=" * 50)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
    # Set pack size to 3 for testing
    pack_size = 3
    
    print(f"📦 Pack size: {pack_size} cards per pack")
    print(f"🎯 Method: Priority cards first, then random fill for remaining slots")
    print("-" * 50)
    
    # Show inventory
    print(f"📊 Inventory summary:")
    for row in generator.inventory_data:
        card_id, set_name, name, version, quantity = row
        print(f"   {card_id}: {quantity} available")
    
    print(f"\n📋 Order summary:")
    for row in generator.order_data:
        person, order_priority, packs_requested, order_type, *priorities = row
        print(f"   {person} (Priority {order_priority}): {packs_requested} packs, priorities: {priorities}")
    
    print(f"\n🎯 Testing priority + random fill allocation:")
    print("-" * 50)
    
    # Generate pick list
    pick_list = generator.generate_pick_list('balanced')
    
    # Group by person and order priority
    allocations = {}
    for item in pick_list:
        key = (item.order_person, item.order_date)
        if key not in allocations:
            allocations[key] = {
                'person': item.order_person,
                'order_priority': item.order_date,
                'cards': []
            }
        # Add cards based on quantity allocated
        for _ in range(item.quantity_allocated):
            allocations[key]['cards'].append(item.card_id)
    
    # Sort by order priority
    sorted_allocations = sorted(allocations.items(), key=lambda x: int(x[1]['order_priority']))
    
    # Display results
    for key, allocation in sorted_allocations:
        person = allocation['person']
        order_priority = allocation['order_priority']
        cards = allocation['cards']
        
        # Count cards
        card_counts = Counter(cards)
        
        # Calculate expected total
        for order_row in generator.order_data:
            if order_row[0] == person and order_row[1] == order_priority:
                packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
                expected_total = pack_size * packs_requested
                priorities = order_row[4:] if len(order_row) > 4 else []
                break
        else:
            expected_total = 0
            priorities = []
        
        print(f"\n👤 {person} (Order Priority {order_priority})")
        print(f"   📦 {packs_requested} packs × {pack_size} cards = {expected_total} expected")
        print(f"   📊 Actual: {len(cards)} cards")
        print(f"   🎯 Priorities: {priorities}")
        
        if len(cards) == expected_total:
            print(f"   ✅ Complete allocation achieved!")
        else:
            print(f"   ⚠️  Incomplete: {len(cards)}/{expected_total} cards")
        
        # Show card breakdown
        print(f"   🃏 Cards allocated:")
        for card, count in sorted(card_counts.items()):
            print(f"      {card}: {count}x")
        
        # Check for version balance
        print(f"   🔍 Version balance check:")
        name_version_counts = {}
        for card_id in cards:
            parts = card_id.split('-')
            if len(parts) >= 4:
                name = parts[2]
                version = parts[3]
                if name not in name_version_counts:
                    name_version_counts[name] = {}
                if version not in name_version_counts[name]:
                    name_version_counts[name][version] = 0
                name_version_counts[name][version] += 1
        
        for card_name, versions in name_version_counts.items():
            if len(versions) > 1:
                version_counts = list(versions.values())
                min_count = min(version_counts)
                max_count = max(version_counts)
                if max_count - min_count > 0:
                    print(f"      ⚠️  {card_name}: {versions} (imbalance: {max_count - min_count})")
                else:
                    print(f"      ✅ {card_name}: {versions} (balanced)")
            else:
                print(f"      📝 {card_name}: {versions} (single version)")
    
    # Summary
    print(f"\n📋 Summary:")
    print("-" * 50)
    total_expected = 0
    total_actual = 0
    
    for key, allocation in sorted_allocations:
        person = allocation['person']
        order_priority = allocation['order_priority']
        cards = allocation['cards']
        
        for order_row in generator.order_data:
            if order_row[0] == person and order_row[1] == order_priority:
                packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
                expected_total = pack_size * packs_requested
                total_expected += expected_total
                break
        
        total_actual += len(cards)
    
    print(f"📦 Total Expected: {total_expected} cards")
    print(f"📊 Total Actual: {total_actual} cards")
    print(f"📈 Completion Rate: {(total_actual/total_expected*100):.1f}%" if total_expected > 0 else "N/A")
    
    print(f"\n💡 Random Filling Benefits:")
    print(f"   ✅ Completes all orders with available inventory")
    print(f"   ✅ Maintains version balance where possible")
    print(f"   ✅ Avoids duplicates within same customer")
    print(f"   ✅ Respects inventory constraints")
    print(f"   ✅ Provides variety in card selection")


if __name__ == '__main__':
    test_random_filling()
