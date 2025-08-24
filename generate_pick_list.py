#!/usr/bin/env python3
"""
CLI tool for generating pick lists with configurable options
"""

import argparse
import sys
from pick_list_generator import PickListGenerator


def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description='Generate pick lists from inventory and orders',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate pick list with 3 cards per pack
  python generate_pick_list.py --pack-size 3

  # Generate pick list with 5 cards per pack and write to sheet
  python generate_pick_list.py --pack-size 5 --write-sheet

  # Generate with custom sheet name
  python generate_pick_list.py --pack-size 3 --write-sheet --sheet-name "My Pick List"

  # Just display results without writing to sheet
  python generate_pick_list.py --pack-size 4 --no-write
        """
    )
    
    # Pack size argument
    parser.add_argument(
        '--pack-size', '-p',
        type=int,
        required=True,
        help='Number of cards per pack (e.g., 3, 4, 5)'
    )
    
    # Sheet writing options
    parser.add_argument(
        '--write-sheet', '-w',
        action='store_true',
        default=True,
        help='Write results to Google Sheet (default: True)'
    )
    
    parser.add_argument(
        '--no-write',
        action='store_true',
        help='Do not write to Google Sheet, just display results'
    )
    
    parser.add_argument(
        '--sheet-name', '-s',
        type=str,
        default='Pick List',
        help='Name of the sheet to write to (default: "Pick List")'
    )
    
    # Sorting preset
    parser.add_argument(
        '--preset',
        type=str,
        default='balanced',
        choices=['balanced', 'priority_first', 'fifo', 'low_stock_first'],
        help='Sorting preset to use (default: balanced)'
    )
    
    # Verbose output
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Handle conflicting options
    if args.no_write:
        args.write_sheet = False
    
    # Display configuration
    print("🎯 Pick List Generator")
    print("=" * 50)
    print(f"📦 Pack Size: {args.pack_size} cards per pack")
    print(f"🎨 Preset: {args.preset}")
    print(f"📝 Write to Sheet: {'Yes' if args.write_sheet else 'No'}")
    if args.write_sheet:
        print(f"📄 Sheet Name: {args.sheet_name}")
    print(f"🔍 Verbose: {'Yes' if args.verbose else 'No'}")
    print()
    
    try:
        # Create pick list generator
        generator = PickListGenerator()
        
        # Set pack size programmatically (bypass interactive input)
        generator.pack_size = args.pack_size
        print(f"📦 Pack size set to: {args.pack_size} cards per pack")
        
        # Generate the pick list
        print("🚀 Starting pick list generation...")
        pick_list = generator.generate_pick_list(rules_preset=args.preset)
        
        if not pick_list:
            print("❌ No pick list generated")
            return 1
        
        print(f"\n✅ Generated pick list with {len(pick_list)} items")
        
        # Display summary with pack-based organization
        print("\n📊 Pick List Summary (Organized by Packs):")
        print("-" * 50)
        
        # Group by person and organize by packs
        from collections import defaultdict
        
        # Extract order information from pick list data
        order_info = {}
        for item in pick_list:
            person = item.order_person
            if person not in order_info:
                order_info[person] = {
                    'order_priority': int(item.order_date) if item.order_date.isdigit() else 999,
                    'packs_requested': item.packs_requested,
                    'pack_size': item.pack_size
                }
        
        # Group cards by person
        person_cards = defaultdict(list)
        for item in pick_list:
            person = item.order_person
            for _ in range(item.quantity_allocated):
                person_cards[person].append(item.card_id)
        
        # Sort by order priority
        sorted_people = sorted(person_cards.keys(), 
                             key=lambda p: order_info.get(p, {}).get('order_priority', 999))
        
        for person in sorted_people:
            cards = person_cards[person]
            order_data = order_info.get(person, {})
            packs_requested = order_data.get('packs_requested', 1)
            pack_size = order_data.get('pack_size', args.pack_size)
            order_priority = order_data.get('order_priority', 999)
            
            print(f"\n👤 {person} (Order Priority: {order_priority})")
            print(f"   📦 {packs_requested} packs × {pack_size} cards = {len(cards)} total cards")
            
            # Organize cards by packs
            pack_organization = {}
            for pack_num in range(1, packs_requested + 1):
                pack_organization[pack_num] = []
            
            # Distribute cards across packs
            current_pack = 1
            for card_id in cards:
                pack_organization[current_pack].append(card_id)
                
                # Move to next pack if current pack is full
                if len(pack_organization[current_pack]) >= pack_size:
                    current_pack += 1
            
            # Display each pack
            for pack_num in range(1, packs_requested + 1):
                pack_cards = pack_organization[pack_num]
                if pack_cards:
                    # Convert card IDs to readable format
                    readable_cards = []
                    for card_id in pack_cards:
                        # Handle card ID format: ivtradingcard-name-version
                        if card_id.startswith('ivtradingcard-'):
                            # Remove 'ivtradingcard-' prefix and split remaining part
                            remaining = card_id[14:]  # Remove 'ivtradingcard-'
                            if '-' in remaining:
                                name, version = remaining.rsplit('-', 1)
                                readable_cards.append(f"{name} v{version}")
                            else:
                                readable_cards.append(card_id)
                        else:
                            readable_cards.append(card_id)
                    print(f"   📦 Pack {pack_num}: {readable_cards}")
                else:
                    print(f"   📦 Pack {pack_num}: (empty)")
            
            # Show version distribution summary
            version_counts = defaultdict(lambda: defaultdict(int))
            for card_id in cards:
                # Handle card ID format: ivtradingcard-name-version
                if card_id.startswith('ivtradingcard-'):
                    # Remove 'ivtradingcard-' prefix and split remaining part
                    remaining = card_id[14:]  # Remove 'ivtradingcard-'
                    if '-' in remaining:
                        name, version = remaining.rsplit('-', 1)
                        version_counts[name][version] += 1
            
            print(f"   🎯 Version Distribution:")
            if version_counts:
                for card_name, versions in sorted(version_counts.items()):
                    version_str = ', '.join([f"v{v}×{c}" for v, c in sorted(versions.items())])
                    print(f"      • {card_name}: {version_str}")
            else:
                print(f"      (No version data available)")
        
        # Write to sheet if requested
        if args.write_sheet:
            print(f"\n📝 Writing to Google Sheet '{args.sheet_name}'...")
            # The pick list is already stored in the generator
            success = generator.write_pick_list_to_sheet(sheet_name=args.sheet_name)
            
            if success:
                print(f"✅ Successfully wrote pick list to '{args.sheet_name}' sheet")
                
                # Get spreadsheet URL if available
                if hasattr(generator, 'spreadsheet_id') and generator.spreadsheet_id:
                    url = f"https://docs.google.com/spreadsheets/d/{generator.spreadsheet_id}"
                    print(f"🔗 View at: {url}")
            else:
                print(f"❌ Failed to write to sheet '{args.sheet_name}'")
                return 1
        
        print("\n🎉 Pick list generation complete!")
        return 0
        
    except KeyboardInterrupt:
        print("\n⚠️ Operation cancelled by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
