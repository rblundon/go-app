# Full Set Rule

## 🎯 Overview

The **Full Set Rule** ensures that when a customer requests `full_set` as a priority, they get one of each unique band member (card name) from the inventory. This is in addition to their individual card preferences.

## 📋 Rule Details

### **Purpose:**
When a customer prioritizes `full_set`, they receive one of each unique card name in the inventory, ensuring they get a complete collection of all band members.

### **Requirements:**
- Customer must request enough packs to cover all unique band members × all versions
- **Formula**: `packs_requested × pack_size >= number_of_unique_band_members × number_of_versions_per_member`
- **Example**: If there are 5 unique band members with 3 versions each, customer needs at least 15 cards total

### **Behavior:**
- **Complete Collection**: Gets one of each version of each unique band member
- **All Versions**: Takes one of each available version of each card
- **Additional to Preferences**: Works alongside individual card preferences
- **Warning System**: Alerts if customer doesn't have enough cards for full set

## 🎵 Band Members Analysis

### **Current Inventory:**
```
🎵 Unique Band Members (Card Names):
   - dongmyeong
   - giuk
   - harin
   - kanghyun
   - yonghoon
📊 Total unique members: 5
📦 Cards needed for full set: 5
```

### **Full Set Requirements:**
- **Minimum Packs**: 3 packs (if pack_size = 5)
- **Minimum Cards**: 15 cards total
- **Result**: 1x dongmyeong v1, v2, v3 + 1x giuk v1, v2, v3 + 1x harin v1, v2, v3 + 1x kanghyun v1, v2, v3 + 1x yonghoon v1, v2, v3

## 📊 Test Results

### **Scenario 1: Customer with Enough Cards**
```
👤 weveteez (Prioritized Person)
   📦 8 packs × 5 cards = 40 total cards
   🎯 Priorities: ['full_set', 'yonghoon', 'kanghyun', 'giuk', 'harin', 'dongmyeong']
   
   🎵 Full Set requested - needs 15 cards for complete band
   ✅ Customer has enough cards (40 >= 15)
   
   📋 Processing full_set (Priority 1):
      🎵 Full Set: Getting one of each version of each band member (15 total)
      ✅ Allocated 1x ivtradingcard-dongmyeong-1 for full set
      ✅ Allocated 1x ivtradingcard-dongmyeong-2 for full set
      ✅ Allocated 1x ivtradingcard-dongmyeong-3 for full set
      ✅ Allocated 1x ivtradingcard-giuk-1 for full set
      ✅ Allocated 1x ivtradingcard-giuk-2 for full set
      ✅ Allocated 1x ivtradingcard-giuk-3 for full set
      ✅ Allocated 1x ivtradingcard-harin-1 for full set
      ✅ Allocated 1x ivtradingcard-harin-2 for full set
      ✅ Allocated 1x ivtradingcard-harin-3 for full set
      ✅ Allocated 1x ivtradingcard-kanghyun-1 for full set
      ✅ Allocated 1x ivtradingcard-kanghyun-2 for full set
      ✅ Allocated 1x ivtradingcard-kanghyun-3 for full set
      ✅ Allocated 1x ivtradingcard-yonghoon-1 for full set
      ✅ Allocated 1x ivtradingcard-yonghoon-2 for full set
      ✅ Allocated 1x ivtradingcard-yonghoon-3 for full set
   
   📋 Processing yonghoon (Priority 2):
      🎨 Version diversity card - will get one of each version
      🎯 Prioritized: Take 1x yonghoon v1, v2, v3 (all versions)
      ✅ Gets complete yonghoon set
   
   📊 Total allocated: 30/40 cards
   🃏 Gets: Full set (15) + Complete yonghoon set (3) + Complete kanghyun set (3) + etc.
```

### **Scenario 2: Customer with Insufficient Cards**
```
👤 Customer with 3 packs × 5 = 15 cards
🎯 Priorities: ['full_set', 'yonghoon']
   
🎵 Full Set requested - needs 15 cards for complete band
⚠️  Warning: Customer requested 15 cards but full set needs 15
✅ Customer has enough cards (15 >= 15) - Full set will be processed
```

## 🔧 Implementation Details

### **Full Set Detection:**
```python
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
```

### **Full Set Processing:**
```python
# Special handling for full_set priority
if priority_name.lower() == "full_set":
    print(f"   📋 Processing {priority_name} (Priority {priority_level}):")
    if total_cards_needed >= full_set_cards_needed:
        # Get one of each version of each unique card name
        unique_names = self.get_unique_card_names()
        print(f"      🎵 Full Set: Getting one of each version of each band member ({full_set_cards_needed} total)")
        
        for card_name in unique_names:
            # Find all available versions of this card
            versions_found = set()
            for key, item in inventory_lookup.items():
                if item['name'].lower() == card_name.lower():
                    available_qty = item['quantity_available'] - item['quantity_allocated']
                    if available_qty > 0:
                        version = item['version']
                        if version not in versions_found:
                            # Allocate 1x of this version for full set
                            pick_item.notes += " [FULL_SET]"
                            versions_found.add(version)
```

### **Integration with Other Rules:**
- **Version Diversity**: Full set gets first available version, then version diversity can get additional versions
- **Prioritized Persons**: Full set works for both regular and prioritized customers
- **Order Priority**: Full set respects FIFO processing order

## 🎯 Benefits

### **1. Complete Collections:**
- ✅ **All Band Members**: Customers get one of each version of each unique member
- ✅ **No Missing Cards**: Ensures complete band representation with all versions
- ✅ **Collection Building**: Perfect for collectors who want everyone in every version

### **2. Flexible Integration:**
- ✅ **Additional to Preferences**: Works alongside individual card choices
- ✅ **Configurable**: Can be enabled/disabled per customer
- ✅ **Smart Allocation**: Takes one of each available version of each card

### **3. Clear Communication:**
- ✅ **Warning System**: Alerts if customer doesn't have enough cards
- ✅ **Transparent Processing**: Clear logging of full set allocation
- ✅ **Special Notes**: Marks cards allocated for full set

## 🚀 Usage Examples

### **Customer Order Examples:**
```
Order 1: ['full_set', 'yonghoon'] 
→ Gets: 1x each version of each band member (15 cards) + 3x yonghoon (v1, v2, v3)

Order 2: ['yonghoon', 'full_set']
→ Gets: 3x yonghoon (v1, v2, v3) + 1x each version of each band member (15 cards)

Order 3: ['full_set'] only
→ Gets: 1x each version of each band member (15 cards total)
```

### **Test the Rule:**
```bash
python test_full_set_rule.py
```

### **Check Full Set Requirements:**
```python
unique_names = generator.get_unique_card_names()
full_set_cards_needed = generator.get_full_set_cards_needed()
print(f"Full set needs {full_set_cards_needed} cards: {unique_names}")
```

## 📋 Rule Priority

The full_set rule works in this order:

1. **Full Set Processing**: Special handling for `full_set` priority
2. **Individual Preferences**: Process other priorities normally
3. **Version Diversity**: Apply version diversity to individual cards
4. **Prioritized Persons**: Apply VIP treatment throughout

### **Priority Hierarchy:**
```
Full Set > Individual Preferences > Version Diversity > Regular Allocation
```

## 🎉 Summary

The Full Set Rule provides:

- 🎵 **Complete Band Collections**: One of each unique band member
- ⚖️ **Smart Requirements**: Ensures customers have enough cards
- 🔧 **Flexible Integration**: Works with all other rules
- 📊 **Transparent Processing**: Clear logging and warnings
- 🎯 **Collection Building**: Perfect for complete band collections

This rule ensures that customers who want complete band collections get exactly what they need! 🎊
