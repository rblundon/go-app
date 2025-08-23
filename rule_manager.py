#!/usr/bin/env python3
"""
Rule Manager - Interactive interface for managing sorting rules
"""

from sorting_rules import SortingRulesEngine, SortingRule, SortingStrategy, RECOMMENDED_RULE_SETS
from pick_list_generator import PickListGenerator


class RuleManager:
    """Interactive manager for sorting rules"""
    
    def __init__(self):
        self.engine = SortingRulesEngine()
        self.generator = PickListGenerator()
    
    def display_menu(self):
        """Display the main menu"""
        print("\n🔧 Sorting Rules Manager")
        print("=" * 30)
        print("1. View Current Rules")
        print("2. Load Preset Rules")
        print("3. Modify Rule Weight")
        print("4. Enable/Disable Rule")
        print("5. Test Rules with Pick List")
        print("6. Save Rules Configuration")
        print("7. Load Rules Configuration")
        print("8. Exit")
        print("-" * 30)
    
    def view_rules(self):
        """Display current rules"""
        self.engine.display_rules()
    
    def load_preset(self):
        """Load a preset rule configuration"""
        print("\n🎯 Available Presets:")
        for i, (name, info) in enumerate(RECOMMENDED_RULE_SETS.items(), 1):
            print(f"{i}. {name}: {info['description']}")
        
        try:
            choice = input("\nEnter preset number (or 'back'): ").strip()
            if choice.lower() == 'back':
                return
            
            preset_names = list(RECOMMENDED_RULE_SETS.keys())
            preset_name = preset_names[int(choice) - 1]
            
            # Load the preset
            preset = RECOMMENDED_RULE_SETS[preset_name]
            print(f"\n📝 Loading '{preset_name}' preset...")
            
            for rule_name, weight, enabled in preset["rules"]:
                self.engine.set_rule_weight(rule_name, weight)
                if enabled:
                    self.engine.enable_rule(rule_name)
                else:
                    self.engine.disable_rule(rule_name)
            
            print(f"✅ Loaded '{preset_name}' preset successfully!")
            
        except (ValueError, IndexError):
            print("❌ Invalid selection")
    
    def modify_weight(self):
        """Modify rule weight"""
        print("\n⚖️ Current Rules:")
        rules = self.engine.rules
        for i, rule in enumerate(rules, 1):
            status = "✅" if rule.enabled else "❌"
            print(f"{i}. {rule.name} [{status}] - Weight: {rule.weight}")
        
        try:
            choice = input("\nEnter rule number to modify (or 'back'): ").strip()
            if choice.lower() == 'back':
                return
            
            rule_index = int(choice) - 1
            rule = rules[rule_index]
            
            print(f"\nCurrent weight for '{rule.name}': {rule.weight}")
            new_weight = float(input("Enter new weight (1.0-5.0): "))
            
            if 1.0 <= new_weight <= 5.0:
                self.engine.set_rule_weight(rule.name, new_weight)
                print(f"✅ Updated '{rule.name}' weight to {new_weight}")
            else:
                print("❌ Weight must be between 1.0 and 5.0")
                
        except (ValueError, IndexError):
            print("❌ Invalid input")
    
    def toggle_rule(self):
        """Enable or disable a rule"""
        print("\n🔄 Toggle Rule Status:")
        rules = self.engine.rules
        for i, rule in enumerate(rules, 1):
            status = "✅ ENABLED" if rule.enabled else "❌ DISABLED"
            print(f"{i}. {rule.name} [{status}]")
        
        try:
            choice = input("\nEnter rule number to toggle (or 'back'): ").strip()
            if choice.lower() == 'back':
                return
            
            rule_index = int(choice) - 1
            rule = rules[rule_index]
            
            if rule.enabled:
                self.engine.disable_rule(rule.name)
                print(f"❌ Disabled '{rule.name}'")
            else:
                self.engine.enable_rule(rule.name)
                print(f"✅ Enabled '{rule.name}'")
                
        except (ValueError, IndexError):
            print("❌ Invalid selection")
    
    def test_rules(self):
        """Test current rules by generating a pick list"""
        print("\n🧪 Testing Current Rules...")
        print("-" * 30)
        
        try:
            # Apply current rules to generator
            self.generator.rules_engine = self.engine
            
            # Generate pick list
            pick_list = self.generator.generate_pick_list("custom")  # Use current rules
            
            if pick_list:
                self.generator.display_pick_list_summary()
                
                # Ask if user wants to save this pick list
                save = input("\n💾 Save this pick list to spreadsheet? (y/n): ").strip().lower()
                if save == 'y':
                    success = self.generator.write_pick_list_to_sheet("Pick_List_Test")
                    if success:
                        print("✅ Pick list saved to 'Pick_List_Test' sheet")
                    else:
                        print("❌ Failed to save pick list")
            else:
                print("❌ No pick list generated")
                
        except Exception as e:
            print(f"❌ Error testing rules: {e}")
    
    def save_configuration(self):
        """Save current rules configuration"""
        filename = input("\nEnter filename (default: my_rules.json): ").strip()
        if not filename:
            filename = "my_rules.json"
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        try:
            self.engine.save_rules_to_file(filename)
            print(f"✅ Rules saved to '{filename}'")
        except Exception as e:
            print(f"❌ Error saving rules: {e}")
    
    def load_configuration(self):
        """Load rules configuration from file"""
        filename = input("\nEnter filename to load: ").strip()
        
        try:
            self.engine.load_rules_from_file(filename)
            print(f"✅ Rules loaded from '{filename}'")
        except Exception as e:
            print(f"❌ Error loading rules: {e}")
    
    def run(self):
        """Run the interactive rule manager"""
        print("🚀 Welcome to the Sorting Rules Manager!")
        
        while True:
            self.display_menu()
            choice = input("\nEnter your choice (1-8): ").strip()
            
            if choice == '1':
                self.view_rules()
            elif choice == '2':
                self.load_preset()
            elif choice == '3':
                self.modify_weight()
            elif choice == '4':
                self.toggle_rule()
            elif choice == '5':
                self.test_rules()
            elif choice == '6':
                self.save_configuration()
            elif choice == '7':
                self.load_configuration()
            elif choice == '8':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1-8.")
            
            input("\nPress Enter to continue...")


def main():
    """Run the rule manager"""
    manager = RuleManager()
    manager.run()


if __name__ == '__main__':
    main()
