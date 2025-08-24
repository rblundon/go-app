#!/usr/bin/env python3
"""
Debug the vector planning logic to understand version balance issues
"""

from collections import defaultdict

def debug_mochi_planning():
    """Debug the planning logic for mochi specifically"""
    
    # Simulate mochi's current state after priority allocation
    current_cards = [
        'ivtradingcard-harin-1',
        'ivtradingcard-harin-2', 
        'ivtradingcard-harin-3'
    ]
    
    # Track current version counts
    current_version_counts = defaultdict(lambda: defaultdict(int))
    for card_id in current_cards:
        parts = card_id.split('-')
        if len(parts) >= 4:
            name = parts[2]
            version = parts[3]
            current_version_counts[name][version] += 1
    
    print("🔍 Debugging mochi's planning logic:")
    print(f"Current cards: {current_cards}")
    print(f"Current version counts: {dict(current_version_counts)}")
    
    # Simulate available inventory (after other allocations)
    available_items = [
        ('key1', {'name': 'dongmyeong', 'version': '1', 'card_id': 'ivtradingcard-dongmyeong-1'}, 1),
        ('key2', {'name': 'dongmyeong', 'version': '2', 'card_id': 'ivtradingcard-dongmyeong-2'}, 2),
        ('key3', {'name': 'dongmyeong', 'version': '3', 'card_id': 'ivtradingcard-dongmyeong-3'}, 2),
        ('key4', {'name': 'kanghyun', 'version': '2', 'card_id': 'ivtradingcard-kanghyun-2'}, 1),
        ('key5', {'name': 'kanghyun', 'version': '3', 'card_id': 'ivtradingcard-kanghyun-3'}, 2),
        ('key6', {'name': 'harin', 'version': '1', 'card_id': 'ivtradingcard-harin-1'}, 1),
        ('key7', {'name': 'harin', 'version': '3', 'card_id': 'ivtradingcard-harin-3'}, 1),
        ('key8', {'name': 'giuk', 'version': '1', 'card_id': 'ivtradingcard-giuk-1'}, 2),
    ]
    
    print(f"\nAvailable items:")
    for key, item, qty in available_items:
        print(f"  {item['name']} v{item['version']}: {qty} available")
    
    # Simulate the planning logic
    remaining_slots = 6
    planned_cards = []
    
    print(f"\n🎯 Planning {remaining_slots} remaining slots:")
    
    # Group available items by name
    available_by_name = defaultdict(list)
    for key, item, qty in available_items:
        available_by_name[item['name']].append((key, item, qty))
    
    # Simulate the planning loop
    for slot in range(remaining_slots):
        print(f"\n  Slot {slot + 1}:")
        
        best_card_name = None
        best_score = -1
        
        for card_name, items in available_by_name.items():
            if not items:
                continue
            
            current_versions = current_version_counts.get(card_name, {})
            available_versions = set(item[1]['version'] for item in items)
            
            # Score calculation
            score = 0
            
            # 1. Balance bonus
            if card_name in current_version_counts:
                versions = current_version_counts[card_name]
                if len(versions) > 1:
                    min_count = min(versions.values())
                    for version in available_versions:
                        current_count = versions.get(version, 0)
                        if current_count < min_count:
                            score += (min_count - current_count) * 10
            
            # 2. Variety bonus
            if card_name not in current_version_counts:
                score += 5
            
            # 3. Available versions bonus
            score += len(available_versions)
            
            # 4. Duplicate penalty
            if card_name in current_version_counts:
                score -= 2
            
            print(f"    {card_name}: score = {score}")
            print(f"      - Current versions: {dict(current_versions)}")
            print(f"      - Available versions: {available_versions}")
            
            if score > best_score:
                best_score = score
                best_card_name = card_name
        
        print(f"    → Best choice: {best_card_name} (score: {best_score})")
        
        if best_card_name:
            # Choose best version
            items = available_by_name[best_card_name]
            current_versions = current_version_counts.get(best_card_name, {})
            
            best_version = None
            best_version_score = -1
            
            print(f"    Version selection for {best_card_name}:")
            
            for key, item, qty in items:
                version = item['version']
                current_count = current_versions.get(version, 0)
                
                version_score = 0
                
                # Balance bonus
                if best_card_name in current_version_counts:
                    versions = current_version_counts[best_card_name]
                    if len(versions) > 1:
                        min_count = min(versions.values())
                        if current_count < min_count:
                            version_score += (min_count - current_count) * 10
                    else:
                        version_score += 5
                else:
                    version_score += 5
                
                # Imbalance penalty
                if current_count > 0:
                    if best_card_name in current_version_counts:
                        versions = current_version_counts[best_card_name]
                        if len(versions) > 1:
                            min_count = min(versions.values())
                            if current_count >= min_count:
                                version_score -= current_count * 5
                        else:
                            version_score -= current_count * 2
                    else:
                        version_score -= current_count * 2
                
                print(f"      v{version}: score = {version_score} (current count: {current_count})")
                
                if version_score > best_version_score:
                    best_version_score = version_score
                    best_version = version
            
            print(f"    → Best version: v{best_version} (score: {best_version_score})")
            
            # Add to plan and update counts
            planned_card = f"ivtradingcard-{best_card_name}-{best_version}"
            planned_cards.append(planned_card)
            current_version_counts[best_card_name][best_version] += 1
            
            # Remove from available items
            available_by_name[best_card_name] = [
                (k, i, q-1) for k, i, q in available_by_name[best_card_name] 
                if i['version'] != best_version or q > 1
            ] + [
                (k, i, q) for k, i, q in available_by_name[best_card_name] 
                if i['version'] == best_version and q > 1
            ]
            available_by_name[best_card_name] = [
                (k, i, q) for k, i, q in available_by_name[best_card_name] if q > 0
            ]
    
    print(f"\n📋 Final planned cards: {planned_cards}")
    print(f"Final version counts: {dict(current_version_counts)}")
    
    # Analyze balance
    print(f"\n📊 Balance Analysis:")
    for card_name, versions in current_version_counts.items():
        if len(versions) > 1:
            min_count = min(versions.values())
            max_count = max(versions.values())
            imbalance = max_count - min_count
            status = "✅ Balanced" if imbalance == 0 else f"⚠️ Imbalanced (diff: {imbalance})"
            print(f"  {card_name}: {dict(versions)} - {status}")

if __name__ == '__main__':
    debug_mochi_planning()
