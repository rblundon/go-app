


#!/usr/bin/env python3
"""
Pick List Generator - Creates optimized pick lists based on sorting rules

This module generates pick lists by matching order_info with inventory
using configurable sorting rules.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import copy
from google_sheets_manager import GoogleSheetsManager
from inventory_module import InventoryReader
from sorting_rules import (
    SortingRulesEngine, PickListItem, SortingStrategy, 
    InventoryAllocationStrategy, create_rules_engine_with_preset
)


class PickListGenerator:
    """Generates optimized pick lists from orders and inventory"""
    
    def __init__(self, spreadsheet_id: str = "1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ"):
        self.spreadsheet_id = spreadsheet_id
        self.sheets_manager = GoogleSheetsManager()
        self.inventory_reader = InventoryReader(spreadsheet_id)
        self.rules_engine = SortingRulesEngine()
        
        # Data storage
        self.inventory_data = []
        self.inventory_headers = []
        self.order_data = []
        self.order_headers = []
        self.pick_list = []
    
    def load_data(self):
        """Load inventory and order data from spreadsheet"""
        print("📖 Loading data from spreadsheet...")
        
        # Load inventory data
        self.inventory_headers, self.inventory_data = self.inventory_reader.read_inventory_tab("Inventory")
        if not self.inventory_headers or not self.inventory_data:
            raise Exception("Failed to load inventory data")
        
        # Load order data
        order_data_raw = self.sheets_manager.read_sheet(self.spreadsheet_id, 'Order_Info!A1:Z1000')
        if not order_data_raw:
            raise Exception("Failed to load order data")
        
        self.order_headers = order_data_raw[0]
        self.order_data = order_data_raw[1:]
        
        print(f"✅ Loaded {len(self.inventory_data)} inventory items")
        print(f"✅ Loaded {len(self.order_data)} orders")
    
    def create_inventory_lookup(self) -> Dict[str, Dict[str, Any]]:
        """Create a lookup dictionary for inventory by name and version"""
        inventory_lookup = {}
        
        for row in self.inventory_data:
            if len(row) >= 5:  # Ensure we have all required fields
                card_id = row[0]
                set_name = row[1]
                name = row[2]
                version = row[3]
                quantity = int(row[4]) if row[4] and str(row[4]).isdigit() else 0
                
                key = f"{name}-{version}"
                inventory_lookup[key] = {
                    'card_id': card_id,
                    'set': set_name,
                    'name': name,
                    'version': version,
                    'quantity_available': quantity,
                    'quantity_allocated': 0  # Track allocations
                }
        
        return inventory_lookup
    
    def parse_order_priorities(self, order_row: List[str]) -> List[str]:
        """Extract priority list from order row"""
        priorities = []
        
        # Priority fields start from index 4 (Priority_1, Priority_2, etc.)
        for i in range(4, len(order_row)):
            if order_row[i] and order_row[i].strip():
                priorities.append(order_row[i].strip())
        
        return priorities
    
    def calculate_order_score(self, order_row: List[str], rule_weights: Dict[str, float]) -> float:
        """Calculate a score for order priority based on enabled rules"""
        score = 0.0
        
        # Order priority score (lower priority number = higher score for FIFO)
        if "Order Date Priority" in rule_weights:
            try:
                order_priority = int(order_row[1]) if order_row[1] else 999
                # Invert so lower priority numbers get higher scores (FIFO)
                priority_score = 10000 - (order_priority * 1000)  # Much higher weight for order priority
                score += priority_score * rule_weights["Order Date Priority"]
            except (ValueError, IndexError):
                pass
        
        # Pack size score (could prioritize certain sizes)
        if "Pack Size Optimization" in rule_weights:
            try:
                pack_size = int(order_row[2]) if order_row[2] else 0
                # Larger packs might get slight priority for efficiency
                pack_score = pack_size * 10
                score += pack_score * rule_weights["Pack Size Optimization"]
            except (ValueError, IndexError):
                pass
        
        # Prioritized person bonus (but not higher than order priority)
        if "Prioritized Person Guarantee" in rule_weights:
            person = order_row[0] if order_row else ""
            # Get prioritized persons from rules
            prioritized_persons = self.get_prioritized_persons()
            if person in prioritized_persons:
                # Lower bonus to ensure order priority takes precedence
                score += 100 * rule_weights["Prioritized Person Guarantee"]  # Reduced bonus for prioritized persons
        
        return score
    
    def get_prioritized_persons(self) -> List[str]:
        """Get list of prioritized persons from rules"""
        prioritized_rule = self.rules_engine.get_rule("Prioritized Person Guarantee")
        if prioritized_rule and prioritized_rule.enabled:
            return prioritized_rule.parameters.get("prioritized_persons", [])
        return []
    
    def should_ensure_full_set(self) -> bool:
        """Check if full set optimization is enabled"""
        full_set_rule = self.rules_engine.get_rule("Full Set Optimization")
        return full_set_rule and full_set_rule.enabled and full_set_rule.parameters.get("ensure_full_set", False)
    
    def get_max_versions_per_person(self) -> int:
        """Get maximum versions per person from rules"""
        full_set_rule = self.rules_engine.get_rule("Full Set Optimization")
        if full_set_rule and full_set_rule.enabled:
            return full_set_rule.parameters.get("max_versions_per_person", 1)
        return 1
    
    def should_ensure_version_diversity(self) -> bool:
        """Check if version diversity for specific cards is enabled"""
        version_diversity_rule = self.rules_engine.get_rule("Version Diversity for Specific Cards")
        return version_diversity_rule and version_diversity_rule.enabled and version_diversity_rule.parameters.get("ensure_all_versions", False)
    
    def get_version_diversity_cards(self) -> List[str]:
        """Get list of cards that should have version diversity"""
        version_diversity_rule = self.rules_engine.get_rule("Version Diversity for Specific Cards")
        if version_diversity_rule and version_diversity_rule.enabled:
            return version_diversity_rule.parameters.get("version_diversity_cards", [])
        return []
    
    def get_max_versions_per_card(self) -> int:
        """Get maximum versions per card from rules"""
        version_diversity_rule = self.rules_engine.get_rule("Version Diversity for Specific Cards")
        if version_diversity_rule and version_diversity_rule.enabled:
            return version_diversity_rule.parameters.get("max_versions_per_card", 3)
        return 3
    
    def get_unique_card_names(self) -> List[str]:
        """Get list of unique card names from inventory"""
        unique_names = set()
        inventory_lookup = self.create_inventory_lookup()
        for key, item in inventory_lookup.items():
            unique_names.add(item['name'])
        return sorted(list(unique_names))
    
    def should_process_full_set(self, priorities: List[str]) -> bool:
        """Check if full_set is in priorities and should be processed"""
        return "full_set" in priorities
    
    def get_full_set_cards_needed(self) -> int:
        """Get number of cards needed for a complete full set"""
        unique_names = self.get_unique_card_names()
        inventory_lookup = self.create_inventory_lookup()
        
        # Count total versions across all unique card names
        total_versions = 0
        for card_name in unique_names:
            versions_for_card = set()
            for key, item in inventory_lookup.items():
                if item['name'].lower() == card_name.lower():
                    versions_for_card.add(item['version'])
            total_versions += len(versions_for_card)
        
        return total_versions
    
    def generate_pick_list(self, rules_preset: str = "balanced") -> List[PickListItem]:
        """Generate the pick list using sorting rules"""
        print(f"🎯 Generating pick list with '{rules_preset}' preset...")
        
        # Load data
        self.load_data()
        
        # Ask for pack size
        pack_size = self.get_pack_size()
        if pack_size is None:
            print("❌ Pack size not specified. Aborting pick list generation.")
            return []
        
        print(f"📦 Pack size set to: {pack_size} cards per pack")
        
        # Set up rules engine
        self.rules_engine = create_rules_engine_with_preset(rules_preset)
        enabled_rules = self.rules_engine.get_enabled_rules()
        
        # Create rule weights dictionary
        rule_weights = {rule.name: rule.weight for rule in enabled_rules}
        
        # Create inventory lookup
        inventory_lookup = self.create_inventory_lookup()
        
        # Calculate scores for orders and sort them
        orders_with_scores = []
        for order_row in self.order_data:
            if len(order_row) >= 4:  # Ensure minimum required fields
                score = self.calculate_order_score(order_row, rule_weights)
                orders_with_scores.append((score, order_row))
        
        # Sort orders by score (highest first)
        orders_with_scores.sort(key=lambda x: x[0], reverse=True)
        
        # Generate pick list items
        pick_list = []
        
        for score, order_row in orders_with_scores:
            person = order_row[0]
            order_priority = order_row[1]
            packs_requested = int(order_row[2]) if order_row[2] and order_row[2].isdigit() else 0
            order_type = order_row[3] if len(order_row) > 3 else ""
            
            # Calculate total cards needed: pack_size * packs_requested
            total_cards_needed = pack_size * packs_requested
            
            # Get priority list
            priorities = self.parse_order_priorities(order_row)
            
            print(f"\n👤 Processing order for {person} (Score: {score:.1f})")
            print(f"   📅 Order Priority: {order_priority}")
            print(f"   📦 Packs Requested: {packs_requested} × {pack_size} cards = {total_cards_needed} total cards")
            print(f"   🎯 Priorities: {priorities}")
            
            # Check if full_set is requested and if customer has enough packs
            full_set_requested = self.should_process_full_set(priorities)
            full_set_cards_needed = self.get_full_set_cards_needed()
            
            if full_set_requested:
                print(f"   🎵 Full Set requested - needs {full_set_cards_needed} cards for complete band")
                if total_cards_needed < full_set_cards_needed:
                    print(f"   ⚠️  Warning: Customer requested {total_cards_needed} cards but full set needs {full_set_cards_needed}")
                else:
                    print(f"   ✅ Customer has enough cards ({total_cards_needed} >= {full_set_cards_needed})")
            
            # Define is_prioritized for use in full_set processing
            is_prioritized = person in self.get_prioritized_persons()
            
            # Process each priority with new rules
            cards_allocated = 0
            versions_allocated_per_person = {}  # Track versions allocated per person
            
            # First pass: Process all priorities in order
            for priority_level, priority_name in enumerate(priorities, 1):
                if cards_allocated >= total_cards_needed:
                    break
                
                # Special handling for full_set priority
                if priority_name.lower() == "full_set":
                    print(f"   📋 Processing {priority_name} (Priority {priority_level}):")
                    if total_cards_needed >= full_set_cards_needed:
                        # Get one of each version of each unique card name
                        unique_names = self.get_unique_card_names()
                        print(f"      🎵 Full Set: Getting one of each version of each band member ({full_set_cards_needed} total)")
                        
                        # Track cards already allocated to this person to avoid duplicates
                        cards_already_allocated_to_person = set()
                        for item in pick_list:
                            if item.order_person == person and item.order_date == order_priority:
                                cards_already_allocated_to_person.add(item.card_id)
                        
                        for card_name in unique_names:
                            if cards_allocated >= total_cards_needed:
                                break
                            
                            # Find all available versions of this card
                            versions_found = set()
                            for key, item in inventory_lookup.items():
                                if item['name'].lower() == card_name.lower():
                                    available_qty = item['quantity_available'] - item['quantity_allocated']
                                    if available_qty > 0:
                                        version = item['version']
                                        if version not in versions_found:
                                            # Skip if this card was already allocated to this person in previous priorities
                                            if item['card_id'] in cards_already_allocated_to_person:
                                                print(f"      ⏭️  Skip {item['card_id']} (already allocated to {person} in previous priorities)")
                                                continue
                                            
                                            # Create pick list item for full set
                                            pick_item = PickListItem(
                                                order_person=person,
                                                order_date=order_priority,
                                                packs_requested=packs_requested,
                                                pack_size=pack_size,
                                                total_cards_needed=total_cards_needed,
                                                card_id=item['card_id'],
                                                card_name=item['name'],
                                                card_version=item['version'],
                                                quantity_needed=1,
                                                quantity_available=available_qty,
                                                quantity_allocated=1,
                                                priority_level=priority_level,
                                                notes=f"Priority {priority_level}: {priority_name} - {card_name} (Version {item['version']})"
                                            )
                                            
                                            pick_list.append(pick_item)
                                            
                                            # Update inventory allocation
                                            inventory_lookup[key]['quantity_allocated'] += 1
                                            cards_allocated += 1
                                            versions_found.add(version)
                                            
                                            # Add special notes
                                            if is_prioritized:
                                                pick_item.notes += " [PRIORITIZED]"
                                            pick_item.notes += " [FULL_SET]"
                                            
                                            print(f"      ✅ Allocated 1x {item['card_id']} for full set")
                            
                            if not versions_found:
                                print(f"      ⚠️  No available {card_name} cards for full set")
                    else:
                        print(f"      ⚠️  Not enough cards requested for full set ({total_cards_needed} < {full_set_cards_needed})")
                    continue  # Skip regular processing for full_set
                
                # Look for matching inventory items
                matching_items = []
                for key, item in inventory_lookup.items():
                    if item['name'].lower() == priority_name.lower():
                        available_qty = item['quantity_available'] - item['quantity_allocated']
                        if available_qty > 0:
                            matching_items.append((key, item, available_qty))
                
                # Sort by version for consistent allocation
                matching_items.sort(key=lambda x: x[1]['version'])
                
                # If no matching items available, log it
                if not matching_items:
                    print(f"   ⚠️  No available inventory for priority '{priority_name}'")
                    continue
                
                # Apply full set, prioritized person, and version diversity rules
                max_versions_per_person = self.get_max_versions_per_person()
                max_versions_per_card = self.get_max_versions_per_card()
                is_prioritized = person in self.get_prioritized_persons()
                is_version_diversity_card = priority_name.lower() in [card.lower() for card in self.get_version_diversity_cards()]
                
                # Track versions allocated for this person
                if priority_name not in versions_allocated_per_person:
                    versions_allocated_per_person[priority_name] = set()
                
                # Allocate from matching items
                for key, item, available_qty in matching_items:
                    if cards_allocated >= total_cards_needed:
                        break
                    
                    version = item['version']
                    card_name = item['name']
                    
                    # For version diversity cards, skip version limits and get all available versions
                    if is_version_diversity_card:
                        # Only check if we already have this specific version
                        if version in versions_allocated_per_person[priority_name]:
                            continue  # Skip if we already have this version
                        # Don't break - continue to get all versions
                    else:
                        # Check version limits for person (only for non-version diversity cards)
                        if max_versions_per_person > 0 and len(versions_allocated_per_person[priority_name]) >= max_versions_per_person:
                            if version in versions_allocated_per_person[priority_name]:
                                continue  # Skip if we already have this version
                            else:
                                break  # Stop if we've reached max versions for this person
                    
                    # Determine allocation strategy
                    if is_prioritized and self.should_ensure_full_set():
                        # Prioritized persons get 1 of each version first
                        if version not in versions_allocated_per_person[priority_name]:
                            needed = min(1, available_qty, total_cards_needed - cards_allocated)  # Take 1 of each version
                        else:
                            continue  # Skip if we already have this version
                    elif is_version_diversity_card and self.should_ensure_version_diversity():
                        # Version diversity cards get 1 of each version
                        if version not in versions_allocated_per_person[priority_name]:
                            needed = min(1, available_qty, total_cards_needed - cards_allocated)  # Take 1 of each version
                        else:
                            continue  # Skip if we already have this version
                    else:
                        # Regular allocation - get 1 of each version
                        if version not in versions_allocated_per_person[priority_name]:
                            needed = min(1, available_qty, total_cards_needed - cards_allocated)  # Take 1 of each version
                        else:
                            continue  # Skip if we already have this version
                    
                    if needed > 0:
                        # Create pick list item
                        pick_item = PickListItem(
                            order_person=person,
                            order_date=order_priority,  # Using order_priority as order_date field
                            packs_requested=packs_requested,
                            pack_size=pack_size,
                            total_cards_needed=total_cards_needed,
                            card_id=item['card_id'],
                            card_name=item['name'],
                            card_version=item['version'],
                            quantity_needed=needed,
                            quantity_available=available_qty,
                            quantity_allocated=needed,
                            priority_level=priority_level,
                            notes=f"Priority {priority_level}: {priority_name} (Version {version})"
                        )
                        
                        pick_list.append(pick_item)
                        
                        # Update inventory allocation
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
                        versions_allocated_per_person[priority_name].add(version)
                        
                        # Add special notes for prioritized persons
                        if is_prioritized:
                            pick_item.notes += " [PRIORITIZED]"
                        
                        print(f"   ✅ Allocated {needed}x {item['name']} v{item['version']} (Priority {priority_level})")
                        if is_prioritized:
                            print(f"      🎯 Prioritized person - ensuring version diversity")
                        elif is_version_diversity_card:
                            print(f"      🎨 Version diversity card - ensuring all versions")
                        else:
                            print(f"      📦 Priority allocation - 1 per version")
            
            print(f"   📊 Total allocated after priorities: {cards_allocated}/{total_cards_needed} cards")
            print(f"   🎯 Versions per person: {versions_allocated_per_person}")
            
            # Second pass: Fill remaining slots with any available cards, minimizing duplicates
            if cards_allocated < total_cards_needed:
                remaining_slots = total_cards_needed - cards_allocated
                print(f"   🔄 Filling remaining {remaining_slots} slots with available cards...")
                
                # Get all available inventory items sorted by name and version
                available_items = []
                for key, item in inventory_lookup.items():
                    available_qty = item['quantity_available'] - item['quantity_allocated']
                    if available_qty > 0:
                        available_items.append((key, item, available_qty))
                
                # Sort by name and version for consistent allocation
                available_items.sort(key=lambda x: (x[1]['name'], x[1]['version']))
                
                # Track cards allocated to this person to minimize duplicates
                # First, collect all cards already allocated to this person from priority processing
                cards_allocated_to_person = set()
                for item in pick_list:
                    if item.order_person == person and item.order_date == order_priority:
                        # Add this card ID to the set (even if it appears multiple times, it's still a duplicate)
                        cards_allocated_to_person.add(item.card_id)
                
                print(f"      📋 Cards already allocated to {person}: {sorted(cards_allocated_to_person)}")
                print(f"      📊 Total cards already allocated: {len(cards_allocated_to_person)}")
                
                slots_filled = 0
                for key, item, available_qty in available_items:
                    if slots_filled >= remaining_slots:
                        break
                    
                    card_id = item['card_id']
                    
                    # Skip if we already have this card (minimize duplicates)
                    if card_id in cards_allocated_to_person:
                        print(f"      ⏭️  Skip {card_id} (already allocated to {person})")
                        continue
                    
                    # Take one of this card
                    needed = min(1, available_qty)
                    
                    if needed > 0:
                        # Create pick list item for remaining slot
                        pick_item = PickListItem(
                            order_person=person,
                            order_date=order_priority,
                            packs_requested=packs_requested,
                            pack_size=pack_size,
                            total_cards_needed=total_cards_needed,
                            card_id=item['card_id'],
                            card_name=item['name'],
                            card_version=item['version'],
                            quantity_needed=needed,
                            quantity_available=available_qty,
                            quantity_allocated=needed,
                            priority_level=0,  # No priority level for remaining slots
                            notes=f"Remaining slot fill: {item['name']} (Version {item['version']})"
                        )
                        
                        pick_list.append(pick_item)
                        
                        # Update inventory allocation
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
                        cards_allocated_to_person.add(card_id)
                        slots_filled += 1
                        
                        # Add special notes
                        if is_prioritized:
                            pick_item.notes += " [PRIORITIZED]"
                        pick_item.notes += " [REMAINING_SLOT]"
                        
                        print(f"      ✅ Filled remaining slot {slots_filled}/{remaining_slots} with 1x {item['card_id']}")
                
                if cards_allocated < total_cards_needed:
                    unfilled_slots = total_cards_needed - cards_allocated
                    print(f"      ⚠️  Could not fill {unfilled_slots} slots - insufficient inventory")
            
            # Third pass: Fill any remaining slots with duplicates allowed, but maintain version balance
            if cards_allocated < total_cards_needed:
                remaining_slots = total_cards_needed - cards_allocated
                print(f"   🔄 Third pass: Filling remaining {remaining_slots} slots with duplicates allowed...")
                
                # Track current version counts to maintain balance
                from collections import defaultdict
                current_version_counts = defaultdict(dict)
                for item in pick_list:
                    if item.order_person == person and item.order_date == order_priority:
                        card_name = item.card_name
                        version = item.card_version
                        if card_name not in current_version_counts:
                            current_version_counts[card_name] = defaultdict(int)
                        current_version_counts[card_name][version] += item.quantity_allocated
                
                # Get all available inventory items sorted by name and version
                available_items = []
                for key, item in inventory_lookup.items():
                    available_qty = item['quantity_available'] - item['quantity_allocated']
                    if available_qty > 0:
                        available_items.append((key, item, available_qty))
                
                # Sort by name and version for consistent allocation
                available_items.sort(key=lambda x: (x[1]['name'], x[1]['version']))
                
                slots_filled = 0
                for key, item, available_qty in available_items:
                    if slots_filled >= remaining_slots:
                        break
                    
                    card_id = item['card_id']
                    card_name = item['name']
                    version = item['version']
                    
                    # Check if adding this card would create imbalance
                    if card_name in current_version_counts:
                        current_versions = current_version_counts[card_name]
                        if len(current_versions) > 1:  # Only check if multiple versions exist
                            # Find the minimum count across all versions
                            min_count = min(current_versions.values())
                            current_count = current_versions.get(version, 0)
                            
                            # If this version already has more than the minimum, skip it
                            if current_count > min_count:
                                print(f"      ⏭️  Skip {card_id} (would create version imbalance)")
                                continue
                    
                    # Take one of this card (duplicates allowed)
                    needed = min(1, available_qty)
                    
                    if needed > 0:
                        # Create pick list item for third pass
                        pick_item = PickListItem(
                            order_person=person,
                            order_date=order_priority,
                            packs_requested=packs_requested,
                            pack_size=pack_size,
                            total_cards_needed=total_cards_needed,
                            card_id=item['card_id'],
                            card_name=item['name'],
                            card_version=item['version'],
                            quantity_needed=needed,
                            quantity_available=available_qty,
                            quantity_allocated=needed,
                            priority_level=0,  # No priority level for third pass
                            notes=f"Third pass fill: {item['name']} (Version {item['version']}) - duplicates allowed"
                        )
                        
                        pick_list.append(pick_item)
                        
                        # Update inventory allocation
                        inventory_lookup[key]['quantity_allocated'] += needed
                        cards_allocated += needed
                        slots_filled += 1
                        
                        # Update version tracking
                        if card_name not in current_version_counts:
                            current_version_counts[card_name] = defaultdict(int)
                        current_version_counts[card_name][version] += needed
                        
                        # Add special notes
                        if is_prioritized:
                            pick_item.notes += " [PRIORITIZED]"
                        pick_item.notes += " [THIRD_PASS]"
                        
                        print(f"      ✅ Third pass: Filled slot {slots_filled}/{remaining_slots} with 1x {item['card_id']} (duplicate allowed)")
                
                if cards_allocated < total_cards_needed:
                    unfilled_slots = total_cards_needed - cards_allocated
                    print(f"      ⚠️  Could not fill {unfilled_slots} slots even with duplicates - insufficient inventory")
            
            print(f"   📊 Final total allocated: {cards_allocated}/{total_cards_needed} cards")
        
        self.pick_list = pick_list
        return pick_list
    
    def get_pack_size(self) -> Optional[int]:
        """Get pack size from user input"""
        print("\n📦 Pack Size Configuration")
        print("-" * 30)
        print("How many cards are in each pack?")
        print("This will be multiplied by 'Pack_Requested' to get total cards needed.")
        
        while True:
            try:
                pack_size_input = input("Enter pack size (number of cards per pack): ").strip()
                
                if pack_size_input.lower() in ['q', 'quit', 'exit']:
                    return None
                
                pack_size = int(pack_size_input)
                
                if pack_size <= 0:
                    print("❌ Pack size must be a positive number")
                    continue
                
                if pack_size > 100:
                    confirm = input(f"⚠️  Pack size {pack_size} seems large. Continue? (y/n): ").strip().lower()
                    if confirm != 'y':
                        continue
                
                return pack_size
                
            except ValueError:
                print("❌ Please enter a valid number")
            except KeyboardInterrupt:
                print("\n❌ Operation cancelled")
                return None
    
    def create_pick_list_sheet_data(self) -> List[List[str]]:
        """Convert pick list to clean format: one row per order with card IDs in columns"""
        if not self.pick_list:
            return []
        
        # Group pick list items by order (person + order_priority)
        orders = {}
        for item in self.pick_list:
            order_key = (item.order_person, item.order_date)  # order_date field contains order_priority
            if order_key not in orders:
                orders[order_key] = {
                    'person': item.order_person,
                    'order_priority': item.order_date,  # order_date field contains order_priority
                    'packs_requested': item.packs_requested,
                    'pack_size': item.pack_size,
                    'total_cards_needed': item.total_cards_needed,
                    'cards': []
                }
            
            # Add cards based on quantity allocated
            for _ in range(item.quantity_allocated):
                orders[order_key]['cards'].append(item.card_id)
        
        # Create headers
        max_cards = max(len(order['cards']) for order in orders.values()) if orders else 0
        headers = ['Person', 'Order_Priority', 'Packs_Requested', 'Pack_Size', 'Total_Cards']
        
        # Add card column headers
        for i in range(max_cards):
            headers.append(f'Card_{i+1}')
        
        # Convert orders to rows
        rows = [headers]
        for order_key, order_data in sorted(orders.items()):
            row = [
                order_data['person'],
                order_data['order_priority'],
                str(order_data['packs_requested']),
                str(order_data['pack_size']),
                str(order_data['total_cards_needed'])
            ]
            
            # Add card IDs
            for i in range(max_cards):
                if i < len(order_data['cards']):
                    row.append(order_data['cards'][i])
                else:
                    row.append('')  # Empty cell for orders with fewer cards
            
            rows.append(row)
        
        return rows
    
    def write_pick_list_to_sheet(self, sheet_name: str = "Pick_List"):
        """Write the pick list to a new sheet"""
        if not self.pick_list:
            print("❌ No pick list to write")
            return False
        
        print(f"📝 Writing pick list to '{sheet_name}' sheet...")
        
        # Convert to sheet data
        sheet_data = self.create_pick_list_sheet_data()
        
        # Write to sheet
        success = self.sheets_manager.write_sheet(
            self.spreadsheet_id, 
            f'{sheet_name}!A1', 
            sheet_data
        )
        
        if success:
            print(f"✅ Pick list written to '{sheet_name}' sheet with {len(self.pick_list)} items")
            return True
        else:
            print(f"❌ Failed to write pick list to '{sheet_name}' sheet")
            return False
    
    def display_pick_list_summary(self):
        """Display a summary of the generated pick list"""
        if not self.pick_list:
            print("❌ No pick list to display")
            return
        
        print(f"\n📊 Pick List Summary")
        print("=" * 50)
        
        # Group pick list items by order
        orders = {}
        for item in self.pick_list:
            order_key = (item.order_person, item.order_date)  # order_date field contains order_priority
            if order_key not in orders:
                orders[order_key] = {
                    'person': item.order_person,
                    'order_priority': item.order_date,  # order_date field contains order_priority
                    'packs_requested': item.packs_requested,
                    'pack_size': item.pack_size,
                    'total_cards_needed': item.total_cards_needed,
                    'cards': []
                }
            
            # Add cards based on quantity allocated
            for _ in range(item.quantity_allocated):
                orders[order_key]['cards'].append(item.card_id)
        
        print(f"📦 Total Orders: {len(orders)}")
        print(f"📋 Total Pick Items: {len(self.pick_list)}")
        
        # Display each order
        print(f"\n📋 Orders:")
        for order_key, order_data in sorted(orders.items()):
            person = order_data['person']
            order_priority = order_data['order_priority']
            packs_requested = order_data['packs_requested']
            pack_size = order_data['pack_size']
            total_cards = order_data['total_cards_needed']
            cards = order_data['cards']
            
            print(f"\n👤 {person} (Order Priority: {order_priority})")
            print(f"   📦 {packs_requested} packs × {pack_size} cards = {total_cards} total cards")
            print(f"   🃏 Cards: {cards}")
            print(f"   ✅ Allocated: {len(cards)}/{total_cards} cards")
        
        # Show inventory impact
        inventory_impact = {}
        for item in self.pick_list:
            key = f"{item.card_name}-{item.card_version}"
            if key not in inventory_impact:
                inventory_impact[key] = 0
            inventory_impact[key] += item.quantity_allocated
        
        print(f"\n📦 Inventory Impact:")
        for card, quantity in sorted(inventory_impact.items()):
            print(f"  {card}: -{quantity}")


def main():
    """Demo the pick list generator"""
    print("🚀 Pick List Generator Demo")
    print("=" * 50)
    
    try:
        # Create generator
        generator = PickListGenerator()
        
        # Generate pick list with balanced preset
        print(f"\n🎯 Testing 'balanced' preset:")
        print("-" * 30)
        
        pick_list = generator.generate_pick_list("balanced")
        if pick_list:
            generator.display_pick_list_summary()
            
            # Ask if user wants to write to sheet
            write_to_sheet = input("\n💾 Write pick list to spreadsheet? (y/n): ").strip().lower()
            if write_to_sheet == 'y':
                generator.write_pick_list_to_sheet("Pick_List")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    main()
