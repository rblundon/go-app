#!/usr/bin/env python3
"""
Test script to verify allocation counts and identify duplicates
"""

from pick_list_generator import PickListGenerator
from collections import Counter


def test_allocation_counts():
    """Test allocation counts and identify duplicates"""
    
    print("🧪 Testing Allocation Counts")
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
        
        # Generate pick list
        pick_list = generator.generate_pick_list('balanced')
        
        # Analyze allocations
        print(f"\n📊 Allocation Analysis:")
        print("-" * 40)
        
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
        
        # Analyze each allocation in order priority order
        sorted_allocations = sorted(allocations.items(), key=lambda x: int(x[1]['order_priority']))
        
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
            print(f"   📦 Expected: {expected_total} cards")
            print(f"   📊 Actual: {len(cards)} cards")
            
            if len(cards) != expected_total:
                print(f"   ⚠️  MISMATCH: Expected {expected_total}, got {len(cards)}")
            
            # Check for duplicates
            duplicates = {card: count for card, count in card_counts.items() if count > 1}
            if duplicates:
                print(f"   🚫 DUPLICATES FOUND:")
                for card, count in duplicates.items():
                    print(f"      {card}: {count}x")
            else:
                print(f"   ✅ No duplicates")
            
            # Show card breakdown
            print(f"   🃏 Card breakdown:")
            for card, count in sorted(card_counts.items()):
                print(f"      {card}: {count}x")
        
        # Overall summary
        print(f"\n📋 Overall Summary:")
        print("-" * 40)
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
        
        if total_expected != total_actual:
            print(f"⚠️  TOTAL MISMATCH: Expected {total_expected}, got {total_actual}")
        else:
            print(f"✅ Total allocation matches expected")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    test_allocation_counts()
