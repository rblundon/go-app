#!/usr/bin/env python3
"""
Sorting Rules System for Pick List Generation

This module defines sorting rules to align order_info with inventory
and generate optimized pick lists.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json


class SortingStrategy(Enum):
    """Enumeration of available sorting strategies"""
    FIFO = "first_in_first_out"  # First orders processed first
    PRIORITY_BASED = "priority_based"  # Based on customer priority levels
    INVENTORY_OPTIMIZATION = "inventory_optimization"  # Optimize inventory turnover
    PACK_SIZE_OPTIMIZATION = "pack_size_optimization"  # Group by pack sizes
    FULL_SET_OPTIMIZATION = "full_set_optimization"  # Ensure one of each card in set
    PRIORITIZED_PERSON = "prioritized_person"  # Guarantee one of each version for prioritized person
    VERSION_DIVERSITY = "version_diversity"  # Ensure one of each version for specific card names
    GEOGRAPHIC = "geographic"  # Sort by location (if available)
    CUSTOM = "custom"  # Custom rule-based sorting


class InventoryAllocationStrategy(Enum):
    """How to allocate inventory when multiple orders want the same item"""
    FIRST_COME_FIRST_SERVE = "fcfs"
    HIGHEST_PRIORITY_FIRST = "priority"
    BALANCED_ALLOCATION = "balanced"
    RANDOM = "random"


@dataclass
class SortingRule:
    """A single sorting rule configuration"""
    name: str
    description: str
    strategy: SortingStrategy
    weight: float = 1.0  # Higher weight = more important
    enabled: bool = True
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PickListItem:
    """An item in the pick list"""
    order_person: str
    order_date: str
    packs_requested: int  # Number of packs requested
    pack_size: int        # Cards per pack
    total_cards_needed: int  # packs_requested * pack_size
    card_id: str
    card_name: str
    card_version: str
    quantity_needed: int
    quantity_available: int
    quantity_allocated: int
    priority_level: int  # 1 = highest priority
    notes: str = ""


class SortingRulesEngine:
    """Engine for managing and applying sorting rules"""
    
    def __init__(self):
        self.rules: List[SortingRule] = []
        self.inventory_strategy = InventoryAllocationStrategy.FIRST_COME_FIRST_SERVE
        self.load_default_rules()
    
    def load_default_rules(self):
        """Load default sorting rules"""
        default_rules = [
            SortingRule(
                name="Pack Quantity Per Version",
                description="Each order gets quantity of each version equal to their total packs ordered (if 3 packs ordered, get 3 of each version)",
                strategy=SortingStrategy.CUSTOM,
                weight=5.0,  # High weight as this is a fundamental rule
                parameters={
                    "quantity_per_version": "packs_requested",
                    "apply_to_all_priorities": True,
                    "ensure_version_quantity": True
                }
            ),
            SortingRule(
                name="Order Date Priority",
                description="Process orders by priority number (FIFO - lower numbers first)",
                strategy=SortingStrategy.FIFO,
                weight=2.0,
                parameters={
                    "priority_field": "Order_Priority",
                    "ascending": True
                }
            ),
            SortingRule(
                name="Customer Priority Matching",
                description="Match customer priorities (Priority_1, Priority_2, etc.)",
                strategy=SortingStrategy.PRIORITY_BASED,
                weight=3.0,
                parameters={
                    "priority_fields": ["Priority_1", "Priority_2", "Priority_3", "Priority_4", "Priority_5", "Priority_6"],
                    "match_exact": True
                }
            ),
            SortingRule(
                name="Full Set Optimization",
                description="Ensure one of each card in the set (one of each version per person)",
                strategy=SortingStrategy.FULL_SET_OPTIMIZATION,
                weight=3.5,
                parameters={
                    "ensure_full_set": True,
                    "max_versions_per_person": 1
                }
            ),
            SortingRule(
                name="Prioritized Person Guarantee",
                description="Guarantee one of each version for prioritized person",
                strategy=SortingStrategy.PRIORITIZED_PERSON,
                weight=4.0,
                parameters={
                    "prioritized_persons": ["weveteez", "valkyrie_trades"],  # Can be configured
                    "guarantee_all_versions": True
                }
            ),
            SortingRule(
                name="Version Diversity for Specific Cards",
                description="Ensure one of each version for specific card names (e.g., yonghoon gets v1, v2, v3)",
                strategy=SortingStrategy.VERSION_DIVERSITY,
                weight=3.0,
                parameters={
                    "version_diversity_cards": ["yonghoon", "kanghyun", "giuk", "harin", "dongmyeong"],
                    "ensure_all_versions": True,
                    "max_versions_per_card": 3  # Default to 3 versions per card
                }
            ),
            SortingRule(
                name="Pack Size Optimization",
                description="Group orders by pack size for efficient picking",
                strategy=SortingStrategy.PACK_SIZE_OPTIMIZATION,
                weight=1.5,
                parameters={
                    "pack_field": "Pack_Requested",
                    "group_similar_sizes": True,
                    "size_tolerance": 2
                }
            ),
            SortingRule(
                name="Low Stock Priority",
                description="Prioritize items with low inventory to prevent stockouts",
                strategy=SortingStrategy.INVENTORY_OPTIMIZATION,
                weight=2.5,
                parameters={
                    "low_stock_threshold": 3,
                    "prioritize_low_stock": True
                }
            )
        ]
        
        self.rules.extend(default_rules)
    
    def add_rule(self, rule: SortingRule):
        """Add a new sorting rule"""
        self.rules.append(rule)
    
    def remove_rule(self, rule_name: str):
        """Remove a sorting rule by name"""
        self.rules = [rule for rule in self.rules if rule.name != rule_name]
    
    def get_rule(self, rule_name: str) -> Optional[SortingRule]:
        """Get a rule by name"""
        for rule in self.rules:
            if rule.name == rule_name:
                return rule
        return None
    
    def enable_rule(self, rule_name: str):
        """Enable a rule"""
        rule = self.get_rule(rule_name)
        if rule:
            rule.enabled = True
    
    def disable_rule(self, rule_name: str):
        """Disable a rule"""
        rule = self.get_rule(rule_name)
        if rule:
            rule.enabled = False
    
    def set_rule_weight(self, rule_name: str, weight: float):
        """Set the weight of a rule"""
        rule = self.get_rule(rule_name)
        if rule:
            rule.weight = weight
    
    def save_rules_to_file(self, filename: str = "sorting_rules.json"):
        """Save rules configuration to file"""
        rules_data = {
            "inventory_strategy": self.inventory_strategy.value,
            "rules": [
                {
                    "name": rule.name,
                    "description": rule.description,
                    "strategy": rule.strategy.value,
                    "weight": rule.weight,
                    "enabled": rule.enabled,
                    "parameters": rule.parameters
                }
                for rule in self.rules
            ]
        }
        
        with open(filename, 'w') as f:
            json.dump(rules_data, f, indent=2)
    
    def load_rules_from_file(self, filename: str = "sorting_rules.json"):
        """Load rules configuration from file"""
        try:
            with open(filename, 'r') as f:
                rules_data = json.load(f)
            
            self.inventory_strategy = InventoryAllocationStrategy(rules_data.get("inventory_strategy", "fcfs"))
            
            self.rules = []
            for rule_data in rules_data.get("rules", []):
                rule = SortingRule(
                    name=rule_data["name"],
                    description=rule_data["description"],
                    strategy=SortingStrategy(rule_data["strategy"]),
                    weight=rule_data["weight"],
                    enabled=rule_data["enabled"],
                    parameters=rule_data["parameters"]
                )
                self.rules.append(rule)
                
        except FileNotFoundError:
            print(f"Rules file {filename} not found, using default rules")
        except Exception as e:
            print(f"Error loading rules: {e}, using default rules")
    
    def get_enabled_rules(self) -> List[SortingRule]:
        """Get all enabled rules sorted by weight (descending)"""
        enabled_rules = [rule for rule in self.rules if rule.enabled]
        return sorted(enabled_rules, key=lambda r: r.weight, reverse=True)
    
    def display_rules(self):
        """Display current rules configuration"""
        print("🔧 Current Sorting Rules Configuration")
        print("=" * 60)
        print(f"📊 Inventory Allocation Strategy: {self.inventory_strategy.value}")
        print(f"📋 Total Rules: {len(self.rules)} ({len(self.get_enabled_rules())} enabled)")
        print()
        
        for i, rule in enumerate(self.rules, 1):
            status = "✅ ENABLED" if rule.enabled else "❌ DISABLED"
            print(f"{i}. {rule.name} [{status}]")
            print(f"   📝 Description: {rule.description}")
            print(f"   ⚖️  Weight: {rule.weight}")
            print(f"   🎯 Strategy: {rule.strategy.value}")
            if rule.parameters:
                print(f"   ⚙️  Parameters: {rule.parameters}")
            print()


# Recommended rule configurations for different scenarios
RECOMMENDED_RULE_SETS = {
    "balanced": {
        "description": "Balanced approach considering order date, priorities, and inventory",
        "rules": [
            ("Order Date Priority", 2.0, True),
            ("Customer Priority Matching", 3.0, True),
            ("Pack Size Optimization", 1.5, True),
            ("Low Stock Priority", 2.0, True)
        ]
    },
    
    "customer_first": {
        "description": "Prioritize customer preferences and order timing",
        "rules": [
            ("Order Date Priority", 3.0, True),
            ("Customer Priority Matching", 4.0, True),
            ("Pack Size Optimization", 1.0, True),
            ("Low Stock Priority", 1.5, False)
        ]
    },
    
    "inventory_optimized": {
        "description": "Optimize inventory turnover and operational efficiency",
        "rules": [
            ("Order Date Priority", 1.5, True),
            ("Customer Priority Matching", 2.0, True),
            ("Pack Size Optimization", 3.0, True),
            ("Low Stock Priority", 3.5, True)
        ]
    },
    
    "simple_fifo": {
        "description": "Simple first-in-first-out processing",
        "rules": [
            ("Order Date Priority", 5.0, True),
            ("Customer Priority Matching", 1.0, False),
            ("Pack Size Optimization", 1.0, False),
            ("Low Stock Priority", 1.0, False)
        ]
    }
}


def create_rules_engine_with_preset(preset_name: str = "balanced") -> SortingRulesEngine:
    """Create a rules engine with a recommended preset"""
    engine = SortingRulesEngine()
    
    if preset_name in RECOMMENDED_RULE_SETS:
        preset = RECOMMENDED_RULE_SETS[preset_name]
        print(f"🎯 Loading preset: {preset_name}")
        print(f"📝 Description: {preset['description']}")
        
        # Apply preset weights and enabled status
        for rule_name, weight, enabled in preset["rules"]:
            engine.set_rule_weight(rule_name, weight)
            if enabled:
                engine.enable_rule(rule_name)
            else:
                engine.disable_rule(rule_name)
    
    return engine


if __name__ == '__main__':
    # Demo the rules system
    print("🚀 Sorting Rules System Demo")
    print("=" * 50)
    
    # Create default engine
    engine = SortingRulesEngine()
    engine.display_rules()
    
    # Save default rules
    engine.save_rules_to_file("default_sorting_rules.json")
    print("💾 Saved default rules to 'default_sorting_rules.json'")
    
    # Demo different presets
    print("\n🎯 Available Presets:")
    for preset_name, preset_info in RECOMMENDED_RULE_SETS.items():
        print(f"  {preset_name}: {preset_info['description']}")
    
    # Create a customer-first engine
    print(f"\n🔧 Creating 'customer_first' preset engine:")
    customer_engine = create_rules_engine_with_preset("customer_first")
    customer_engine.display_rules()
