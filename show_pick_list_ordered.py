#!/usr/bin/env python3
"""
Show Pick List in Order Priority Order
"""

from pick_list_generator import PickListGenerator
from collections import Counter


def show_pick_list_ordered():
    """Show the pick list results sorted by order priority"""
    
    print("📋 Pick List Results (Order Priority Order)")
    print("=" * 50)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
    # Set pack size
    pack_size = 3
    
    print(f"📦 Pack size: {pack_size} cards per pack")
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
                break
        else:
            expected_total = 0
        
        print(f"\n👤 {person} (Order Priority {order_priority})")
        print(f"   📦 {packs_requested} packs × {pack_size} cards = {expected_total} expected")
        print(f"   📊 Actual: {len(cards)} cards")
        
        if len(cards) != expected_total:
            print(f"   ⚠️  Difference: {len(cards) - expected_total} cards")
        
        # Show card breakdown
        print(f"   🃏 Cards allocated:")
        for card, count in sorted(card_counts.items()):
            print(f"      {card}: {count}x")
    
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
    print(f"📈 Efficiency: {(total_actual/total_expected*100):.1f}%" if total_expected > 0 else "N/A")


if __name__ == '__main__':
    show_pick_list_ordered()
