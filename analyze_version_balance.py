#!/usr/bin/env python3
"""
Analyze version balance across multiple test runs
"""

import subprocess
import re
from collections import defaultdict, Counter

def run_test():
    """Run a single test and extract card distributions"""
    result = subprocess.run([
        'python', 'generate_pick_list.py', 
        '--pack-size', '3', 
        '--no-write', 
        '--verbose'
    ], capture_output=True, text=True)
    
    # Extract card distributions for each person
    distributions = {}
    current_person = None
    
    for line in result.stdout.split('\n'):
        # Look for person headers
        person_match = re.match(r'👤 (\w+): \d+ cards', line)
        if person_match:
            current_person = person_match.group(1)
            distributions[current_person] = []
            continue
        
        # Look for card entries
        card_match = re.match(r'   • (\w+) v(\d+)', line)
        if card_match and current_person:
            card_name = card_match.group(1)
            version = card_match.group(2)
            distributions[current_person].append(f"{card_name}-v{version}")
    
    return distributions

def analyze_version_balance(cards):
    """Analyze version balance for a list of cards"""
    # Group by card name
    card_versions = defaultdict(list)
    for card in cards:
        name, version = card.split('-v')
        card_versions[name].append(version)
    
    # Analyze balance
    analysis = {}
    for card_name, versions in card_versions.items():
        version_counts = Counter(versions)
        analysis[card_name] = {
            'versions': dict(version_counts),
            'total': len(versions),
            'unique_versions': len(version_counts),
            'is_balanced': len(set(version_counts.values())) <= 1,
            'imbalance': max(version_counts.values()) - min(version_counts.values()) if version_counts else 0
        }
    
    return analysis

def main():
    print("🔍 Running 5 test runs to analyze version balance...")
    print("=" * 60)
    
    all_results = []
    
    for run_num in range(1, 6):
        print(f"\n🎯 Test Run {run_num}:")
        distributions = run_test()
        all_results.append(distributions)
        
        # Focus on the problematic orders
        for person in ['wonpilbelievesinyou', 'mochi']:
            if person in distributions:
                cards = distributions[person]
                analysis = analyze_version_balance(cards)
                
                print(f"  👤 {person}: {len(cards)} cards")
                
                # Show version distribution
                for card_name, info in analysis.items():
                    versions_str = ', '.join([f"v{v}×{c}" for v, c in info['versions'].items()])
                    balance_status = "✅ Balanced" if info['is_balanced'] else f"⚠️ Imbalanced (diff: {info['imbalance']})"
                    print(f"    • {card_name}: {versions_str} - {balance_status}")
    
    print(f"\n📊 Summary Analysis:")
    print("=" * 60)
    
    # Analyze consistency across runs
    for person in ['wonpilbelievesinyou', 'mochi']:
        print(f"\n👤 {person} - Consistency Analysis:")
        
        # Check if results are identical across runs
        first_run_cards = sorted(all_results[0].get(person, []))
        identical_runs = 0
        
        for i, result in enumerate(all_results):
            current_cards = sorted(result.get(person, []))
            if current_cards == first_run_cards:
                identical_runs += 1
            else:
                print(f"  Run {i+1}: Different from Run 1")
        
        print(f"  Identical runs: {identical_runs}/5")
        
        # Analyze version balance issues
        if person in all_results[0]:
            analysis = analyze_version_balance(all_results[0][person])
            imbalanced_cards = [name for name, info in analysis.items() if not info['is_balanced']]
            
            if imbalanced_cards:
                print(f"  ⚠️ Imbalanced cards: {', '.join(imbalanced_cards)}")
            else:
                print(f"  ✅ All cards balanced")

if __name__ == '__main__':
    main()
