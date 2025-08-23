#!/usr/bin/env python3
"""
Version Count Validation Test
"""

from pick_list_generator import PickListGenerator
from collections import Counter, defaultdict


def validate_version_quantities():
    """Validate that version quantities are consistent for each card"""
    
    print("🔍 Version Count Validation")
    print("=" * 50)
    
    # Create generator
    generator = PickListGenerator()
    generator.load_data()
    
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
    
    # Validate each allocation
    for key, allocation in sorted_allocations:
        person = allocation['person']
        order_priority = allocation['order_priority']
        cards = allocation['cards']
        
        print(f"\n👤 {person} (Order Priority {order_priority})")
        print("-" * 40)
        
        # Count cards by name and version
        card_counts = Counter(cards)
        name_version_counts = defaultdict(dict)
        
        for card_id in cards:
            # Parse card_id to get name and version
            parts = card_id.split('-')
            if len(parts) >= 4:  # ivtradingcard-yonghoon-1 has 4 parts
                name = parts[2]  # e.g., 'yonghoon' from 'ivtradingcard-yonghoon-1'
                version = parts[3]  # e.g., '1' from 'ivtradingcard-yonghoon-1'
                name_version_counts[name][version] = card_counts[card_id]
        
        # Check for version inconsistencies
        issues_found = []
        for card_name, versions in name_version_counts.items():
            if len(versions) > 1:  # Only check if there are multiple versions
                version_counts = list(versions.values())
                min_count = min(version_counts)
                max_count = max(version_counts)
                
                if max_count - min_count > 0:
                    issues_found.append({
                        'card_name': card_name,
                        'versions': versions,
                        'min_count': min_count,
                        'max_count': max_count,
                        'difference': max_count - min_count
                    })
        
        # Display results
        if issues_found:
            print(f"   ⚠️  VERSION INCONSISTENCIES FOUND:")
            for issue in issues_found:
                print(f"      {issue['card_name']}: {issue['versions']}")
                print(f"         Min: {issue['min_count']}, Max: {issue['max_count']}, Difference: {issue['difference']}")
        else:
            print(f"   ✅ All version quantities are consistent")
        
        # Show detailed breakdown
        print(f"   📊 Card breakdown:")
        for card_name, versions in sorted(name_version_counts.items()):
            version_str = ", ".join([f"v{v}:{count}x" for v, count in sorted(versions.items())])
            print(f"      {card_name}: {version_str}")


if __name__ == '__main__':
    validate_version_quantities()
