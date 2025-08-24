#!/usr/bin/env python3
"""
Test to check harin card availability for mochi
"""

from pick_list_generator import PickListGenerator

def main():
    print("🔍 Testing harin card availability for mochi...")
    
    # Create generator
    generator = PickListGenerator()
    generator.pack_size = 3
    
    # Generate pick list
    pick_list = generator.generate_pick_list("balanced")
    
    # Check mochi's cards
    mochi_cards = []
    for item in pick_list:
        if item.order_person.lower() == 'mochi':
            for _ in range(item.quantity_allocated):
                mochi_cards.append(f"{item.card_name} v{item.card_version}")
    
    print(f"\n👤 Mochi's total cards: {len(mochi_cards)}")
    print(f"🎯 Mochi's cards: {mochi_cards}")
    
    # Count harin cards
    harin_count = sum(1 for card in mochi_cards if 'harin' in card.lower())
    print(f"🎯 Mochi's harin cards: {harin_count}")
    
    # Check if mochi got more than 3 harin cards (the 3 from priority phase)
    if harin_count > 3:
        print(f"✅ Mochi got {harin_count - 3} additional harin cards in random assignment")
    else:
        print(f"❌ Mochi only got {harin_count} harin cards total (no additional in random assignment)")

if __name__ == '__main__':
    main()
