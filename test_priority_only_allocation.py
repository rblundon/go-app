#!/usr/bin/env python3
"""
Test Priority-Only Allocation Method
"""

from pick_list_generator import PickListGenerator
from collections import Counter


def test_priority_only_allocation():
    """Test the new priority-only allocation method"""
    
    print("🎯 Testing Priority-Only Allocation Method")
    print("=" * 50)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
    # Set pack size to 3 for testing
    pack_size = 3
    
    print(f"📦 Pack size: {pack_size} cards per pack")
    print(f"🎯 Method: Only allocate priority cards, leave remaining slots blank")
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
    
    print(f"\n🎯 Testing priority-only allocation:")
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
        
        if len(cards) != expected_total:
            blank_slots = expected_total - len(cards)
            print(f"   ⏸️  Blank slots: {blank_slots} (priority-only allocation)")
        
        # Show card breakdown
        print(f"   🃏 Cards allocated:")
        for card, count in sorted(card_counts.items()):
            print(f"      {card}: {count}x")
        
        # Show blank slots
        if len(cards) < expected_total:
            print(f"   📝 Blank slots: {expected_total - len(cards)} slots left for manual filling")
    
    # Summary
    print(f"\n📋 Summary:")
    print("-" * 50)
    total_expected = 0
    total_actual = 0
    total_blank = 0
    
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
        total_blank += (expected_total - len(cards))
    
    print(f"📦 Total Expected: {total_expected} cards")
    print(f"📊 Total Allocated: {total_actual} cards")
    print(f"⏸️  Total Blank Slots: {total_blank} cards")
    print(f"📈 Priority Allocation Rate: {(total_actual/total_expected*100):.1f}%" if total_expected > 0 else "N/A")
    
    print(f"\n💡 Benefits of Priority-Only Allocation:")
    print(f"   ✅ Ensures customers get their priority cards first")
    print(f"   ✅ Prevents inventory conflicts between orders")
    print(f"   ✅ Allows manual control over remaining slots")
    print(f"   ✅ Maintains order priority fairness")
    print(f"   ✅ Reduces complex allocation conflicts")


if __name__ == '__main__':
    test_priority_only_allocation()
