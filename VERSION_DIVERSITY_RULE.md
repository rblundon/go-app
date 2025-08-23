# Version Diversity Rule for Specific Cards

## 🎯 Overview

The **Version Diversity Rule** ensures that when a customer chooses a specific card as a priority, they get one of each version of that card (e.g., if they choose "yonghoon", they get one of each: yonghoon-v1, yonghoon-v2, yonghoon-v3).

## 📋 Rule Details

### **Purpose:**
When a customer prioritizes a specific card name, ensure they receive one of each version of that card rather than multiple copies of the same version.

### **Configuration:**
```python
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
)
```

### **Behavior:**
- **Configurable Cards**: List of card names that should have version diversity
- **One of Each**: Customer gets exactly one of each available version
- **Max Versions**: Configurable limit on how many versions to include
- **Priority Over Person Limits**: Version diversity takes precedence over general person limits

## 🎯 Example Scenarios

### **Scenario 1: Customer Chooses "yonghoon"**
```
Customer Priority: yonghoon
Available Versions: yonghoon-v1, yonghoon-v2, yonghoon-v3
Result: Customer gets 1x yonghoon-v1, 1x yonghoon-v2, 1x yonghoon-v3
```

### **Scenario 2: Customer Chooses "harin"**
```
Customer Priority: harin
Available Versions: harin-v1, harin-v2, harin-v3
Result: Customer gets 1x harin-v1, 1x harin-v2, 1x harin-v3
```

### **Scenario 3: Regular Card (Not in Version Diversity List)**
```
Customer Priority: some_other_card
Available Versions: some_other_card-v1, some_other_card-v2
Result: Customer gets multiple of same version (regular allocation)
```

## 🔧 Implementation Details

### **Rule Priority:**
```python
# For version diversity cards, skip version limits and get all available versions
if is_version_diversity_card:
    # Only check if we already have this specific version
    if version in versions_allocated_per_person[priority_name]:
        continue  # Skip if we already have this version
    # Don't break - continue to get all versions
else:
    # Check version limits for person (only for non-version diversity cards)
    if max_versions_per_person > 0 and len(versions_allocated_per_person[priority_name]) >= max_versions_per_person:
        # Regular person limits apply
```

### **Allocation Strategy:**
```python
if is_version_diversity_card and generator.should_ensure_version_diversity():
    if version not in versions_allocated_per_person[priority_name]:
        needed = 1  # Take exactly one of each version
    else:
        continue  # Skip if we already have this version
else:
    # Regular allocation
    needed = min(total_cards_needed - cards_allocated, available_qty)
```

## 📊 Test Results

### **Simple Test Output:**
```
🎯 Rules Configuration:
   Version Diversity: ✅ Enabled
   Version Diversity Cards: ['yonghoon']
   Max Versions Per Card: 3

📦 Available Yonghoon Cards:
   ivtradingcard-yonghoon-1 - yonghoon v1 - Qty: 4
   ivtradingcard-yonghoon-2 - yonghoon v2 - Qty: 4
   ivtradingcard-yonghoon-3 - yonghoon v3 - Qty: 4

👤 Simulating Customer: test_customer
   📦 3 packs × 5 cards = 15 total cards
   🎯 Priority: ['yonghoon']
   
   📋 Processing yonghoon (Priority 1):
      🎨 Version diversity card - will get one of each version (max 3)
      🎨 Version Diversity: Take 1x yonghoon v1 (ensuring all versions)
      ✅ Allocated 1x ivtradingcard-yonghoon-1
      🎨 Version Diversity: Take 1x yonghoon v2 (ensuring all versions)
      ✅ Allocated 1x ivtradingcard-yonghoon-2
      🎨 Version Diversity: Take 1x yonghoon v3 (ensuring all versions)
      ✅ Allocated 1x ivtradingcard-yonghoon-3
   
   📊 Total allocated: 3/15 cards
   🎯 Versions allocated: {'yonghoon': {'3', '2', '1'}}
   🃏 Cards they would get: ['ivtradingcard-yonghoon-3', 'ivtradingcard-yonghoon-2', 'ivtradingcard-yonghoon-1']
```

### **Real Customer Test Output:**
```
👤 Processing wonpilbelievesinyou (Score: 2043.0)
   📦 3 packs × 5 cards = 15 total cards
   🎯 Priorities: ['yonghoon']
   👤 Regular Customer
   📋 Processing yonghoon (Priority 1):
      🎨 Version diversity card - will get one of each version
      🎨 Version Diversity: Take 1x yonghoon v1 (ensuring all versions)
      ✅ Allocated 1x ivtradingcard-yonghoon-1
      🎨 Version Diversity: Take 1x yonghoon v2 (ensuring all versions)
      ✅ Allocated 1x ivtradingcard-yonghoon-2
      🎨 Version Diversity: Take 1x yonghoon v3 (ensuring all versions)
      ✅ Allocated 1x ivtradingcard-yonghoon-3
   📊 Total allocated: 3/15 cards
   🎯 Versions allocated: {'yonghoon': {'2', '1', '3'}}

Result: ['ivtradingcard-yonghoon-1', 'ivtradingcard-yonghoon-2', 'ivtradingcard-yonghoon-3']
```

## 🎯 Benefits

### **1. Collection Building:**
- ✅ **Complete Sets**: Customers get one of each version
- ✅ **No Duplicates**: Prevents getting multiple of the same version
- ✅ **Diverse Collection**: Ensures variety in card versions

### **2. Fair Distribution:**
- ✅ **Version Balance**: Spreads demand across all versions
- ✅ **Inventory Optimization**: Prevents one version from being depleted
- ✅ **Customer Satisfaction**: Customers get diverse collections

### **3. Configurable:**
- ✅ **Flexible Cards**: Can specify which cards get version diversity
- ✅ **Adjustable Limits**: Can set max versions per card
- ✅ **Easy Management**: Simple to enable/disable and configure

## 🚀 Usage

### **Enable the Rule:**
```python
# Enable version diversity rule
generator.rules_engine.enable_rule("Version Diversity for Specific Cards")

# Configure which cards get version diversity
version_diversity_rule = generator.rules_engine.get_rule("Version Diversity for Specific Cards")
if version_diversity_rule:
    version_diversity_rule.parameters["version_diversity_cards"] = ["yonghoon", "kanghyun", "giuk", "harin", "dongmyeong"]
    version_diversity_rule.parameters["max_versions_per_card"] = 3
```

### **Test the Rule:**
```bash
# Test with all rules
python test_version_diversity.py

# Test with only version diversity
python test_version_diversity_simple.py
```

### **Check Configuration:**
```python
print(f"Version Diversity: {'✅ Enabled' if generator.should_ensure_version_diversity() else '❌ Disabled'}")
print(f"Version Diversity Cards: {generator.get_version_diversity_cards()}")
print(f"Max Versions Per Card: {generator.get_max_versions_per_card()}")
```

## 📋 Rule Priority

The version diversity rule works in this order:

1. **Version Diversity Check**: First check if card is in version diversity list
2. **Person Limits**: Then check general person version limits
3. **Allocation Strategy**: Apply appropriate allocation method

### **Priority Hierarchy:**
```
Version Diversity Cards > Person Limits > Regular Allocation
```

## 🎉 Summary

The Version Diversity Rule provides:

- 🎨 **Version Diversity**: One of each version for specific cards
- ⚖️ **Fair Distribution**: Balances demand across versions
- 🔧 **Configurable**: Easy to set up and adjust
- 📊 **Transparent**: Clear logging of rule application
- 🎯 **Collection Building**: Helps customers build complete sets

This rule ensures that customers who prioritize specific cards get diverse, complete collections rather than multiple copies of the same version! 🎯
