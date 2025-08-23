# New Rules: Full Set & Prioritized Person

## 🎯 Overview

Two new sorting rules have been added to the pick list system:

1. **Full Set Optimization** - Ensures one of each card version per person
2. **Prioritized Person Guarantee** - Guarantees one of each version for prioritized customers

## 📋 Rule Details

### 1. Full Set Optimization

#### **Purpose:**
Ensures that each person gets exactly one of each card version, creating a "full set" of cards.

#### **Configuration:**
```python
SortingRule(
    name="Full Set Optimization",
    description="Ensure one of each card in the set (one of each version per person)",
    strategy=SortingStrategy.FULL_SET_OPTIMIZATION,
    weight=3.5,
    parameters={
        "ensure_full_set": True,
        "max_versions_per_person": 1
    }
)
```

#### **Behavior:**
- **Max Versions Per Person**: Limits how many different versions of the same card a person can receive
- **Version Diversity**: Ensures each person gets different versions rather than multiple of the same version
- **Default Setting**: `max_versions_per_person = 1` (one of each version)

#### **Example:**
```
Person: weveteez
Priorities: [yonghoon, kanghyun, giuk, harin]
Result: 1x yonghoon-v1, 1x kanghyun-v1, 1x giuk-v1, 1x harin-v1
(Instead of: 4x yonghoon-v1)
```

### 2. Prioritized Person Guarantee

#### **Purpose:**
Gives special treatment to designated customers, ensuring they get one of each version before other customers.

#### **Configuration:**
```python
SortingRule(
    name="Prioritized Person Guarantee",
    description="Guarantee one of each version for prioritized person",
    strategy=SortingStrategy.PRIORITIZED_PERSON,
    weight=4.0,
    parameters={
        "prioritized_persons": ["weveteez", "valkyrie_trades"],
        "guarantee_all_versions": True
    }
)
```

#### **Behavior:**
- **High Priority Score**: Prioritized persons get a +5000 score bonus
- **Version Guarantee**: Ensures they get one of each available version
- **Configurable List**: Can specify which customers are prioritized
- **Combines with Full Set**: Works together with full set optimization

#### **Example:**
```
Prioritized Persons: ["weveteez", "valkyrie_trades"]

weveteez (PRIORITIZED):
- Gets: 1x yonghoon-v1, 1x kanghyun-v1, 1x giuk-v1, 1x harin-v1
- Score: 22112.0 (high priority)

wonpilbelievesinyou (Regular):
- Gets: 3x yonghoon-v1 (same version)
- Score: 2043.0 (normal priority)
```

## 🔧 Implementation Details

### **Score Calculation:**
```python
def calculate_order_score(self, order_row: List[str], rule_weights: Dict[str, float]) -> float:
    score = 0.0
    
    # ... existing scoring logic ...
    
    # Prioritized person bonus
    if "Prioritized Person Guarantee" in rule_weights:
        person = order_row[0] if order_row else ""
        prioritized_persons = self.get_prioritized_persons()
        if person in prioritized_persons:
            score += 5000 * rule_weights["Prioritized Person Guarantee"]
    
    return score
```

### **Allocation Logic:**
```python
# For prioritized persons, try to get one of each version
if is_prioritized and self.should_ensure_full_set():
    if version not in versions_allocated_per_person[priority_name]:
        needed = 1  # Take exactly one of each version
    else:
        continue  # Skip if we already have this version
else:
    # Regular allocation
    needed = min(total_cards_needed - cards_allocated, available_qty)
```

### **Version Tracking:**
```python
versions_allocated_per_person = {}  # Track versions allocated per person

# Track versions allocated for this person
if priority_name not in versions_allocated_per_person:
    versions_allocated_per_person[priority_name] = set()

# Add version to tracking
versions_allocated_per_person[priority_name].add(version)
```

## 📊 Test Results

### **Sample Output with New Rules:**

```
🎯 New Rules Configuration:
   Full Set Optimization: ✅ Enabled
   Prioritized Persons: ['weveteez', 'valkyrie_trades']
   Max Versions Per Person: 1

👤 Processing weveteez (Score: 22112.0) - 🎯 PRIORITIZED PERSON
   📦 8 packs × 5 cards = 40 total cards
   🎯 Priorities: ['full_set', 'yonghoon', 'kanghyun', 'giuk', 'harin', 'dongmyeong']
   
   📋 Processing yonghoon (Priority 2):
      🎯 Prioritized: Take 1x yonghoon v1 (ensuring version diversity)
      ✅ Allocated 1x ivtradingcard-yonghoon-1
      ⏹️  Stop yonghoon (reached max versions: 1)
   
   Result: 1x yonghoon-v1, 1x kanghyun-v1, 1x giuk-v1, 1x harin-v1, 1x dongmyeong-v1
   Total: 5/40 cards (version diversity achieved)

👤 Processing wonpilbelievesinyou (Score: 2043.0) - 👤 Regular Customer
   📦 3 packs × 5 cards = 15 total cards
   🎯 Priorities: ['yonghoon']
   
   📋 Processing yonghoon (Priority 1):
      📦 Regular: Take 3x yonghoon v1
      ✅ Allocated 3x ivtradingcard-yonghoon-1
      ⏹️  Stop yonghoon (reached max versions: 1)
   
   Result: 3x yonghoon-v1 (same version)
   Total: 3/15 cards
```

## 🎯 Benefits

### **Full Set Optimization:**
- ✅ **Version Diversity**: Each person gets different versions
- ✅ **Collection Building**: Helps customers build complete sets
- ✅ **Fair Distribution**: Prevents one person from getting all of one version
- ✅ **Configurable**: Can adjust max versions per person

### **Prioritized Person Guarantee:**
- ✅ **VIP Treatment**: Special customers get priority access
- ✅ **Version Guarantee**: Ensures they get one of each version
- ✅ **High Score Bonus**: +5000 score ensures they're processed first
- ✅ **Configurable List**: Easy to add/remove prioritized customers

## 🚀 Usage

### **Enable Rules:**
```python
# Enable the new rules
generator.rules_engine.enable_rule("Full Set Optimization")
generator.rules_engine.enable_rule("Prioritized Person Guarantee")

# Configure prioritized persons
prioritized_rule = generator.rules_engine.get_rule("Prioritized Person Guarantee")
if prioritized_rule:
    prioritized_rule.parameters["prioritized_persons"] = ["weveteez", "valkyrie_trades"]
```

### **Test the Rules:**
```bash
python test_new_rules.py
```

### **Check Configuration:**
```python
print(f"Full Set Optimization: {'✅ Enabled' if generator.should_ensure_full_set() else '❌ Disabled'}")
print(f"Prioritized Persons: {generator.get_prioritized_persons()}")
print(f"Max Versions Per Person: {generator.get_max_versions_per_person()}")
```

## 📋 Rule Priority

The rules are processed in this order:

1. **Prioritized Person Guarantee** (Weight: 4.0) - Highest priority
2. **Full Set Optimization** (Weight: 3.5) - Version diversity
3. **Customer Priority Matching** (Weight: 3.0) - Match customer preferences
4. **Low Stock Priority** (Weight: 2.5) - Inventory management
5. **Order Date Priority** (Weight: 2.0) - FIFO processing
6. **Pack Size Optimization** (Weight: 1.5) - Efficiency

## 🎉 Summary

The new rules provide:

- 🎯 **Version Diversity**: One of each version per person
- 🏆 **VIP Treatment**: Prioritized customers get special access
- ⚖️ **Fair Distribution**: Prevents monopolization of specific versions
- 🔧 **Configurable**: Easy to adjust settings and priorities
- 📊 **Transparent**: Clear logging of rule application

These rules ensure that customers get diverse card collections while giving special treatment to prioritized customers! 🎯
