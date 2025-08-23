# Pack Quantity Per Version Rule

## 🎯 Overview

The **Pack Quantity Per Version Rule** ensures that each order gets a quantity of each version equal to their total packs ordered. This is the first and most fundamental rule in the sorting system.

## 📋 Rule Details

### **Purpose:**
When a customer orders multiple packs, they receive the same quantity of each version of their chosen cards. This ensures consistency and fairness in card distribution.

### **Formula:**
```
Quantity per version = min(packs_requested, available_inventory_per_version)
```

### **Example:**
- Customer orders **3 packs**
- Priority card has **3 versions** (v1, v2, v3)
- **Result**: Customer gets **3 of each version** (3×v1, 3×v2, 3×v3)

## 🎯 Implementation

### **Rule Priority:**
This rule has the highest weight (5.0) and is processed first in the sorting order.

### **Allocation Logic:**
1. **Calculate target quantity**: `packs_requested` per version
2. **Check inventory constraints**: Limited by available quantity
3. **Apply to all priorities**: Works for any card priority (not just version diversity cards)
4. **Respect total limits**: Cannot exceed `total_cards_needed`

### **Code Implementation:**
```python
# Determine allocation strategy
if version not in versions_allocated_per_person[priority_name]:
    needed = min(packs_requested, available_qty, total_cards_needed - cards_allocated)
else:
    continue  # Skip if we already have this version
```

## 📊 Test Results

### **Scenario 1: Sufficient Inventory**
```
👤 Customer orders 3 packs
🎯 Priority: yonghoon
📦 Available: 4 of each version
✅ Result: 3×v1, 3×v2, 3×v3 (9 total cards)
```

### **Scenario 2: Limited Inventory**
```
👤 Customer orders 5 packs  
🎯 Priority: harin
📦 Available: 4×v1, 2×v2, 4×v3
✅ Result: 4×v1, 2×v2, 4×v3 (10 total cards)
⚠️  Limited by v2 inventory (only 2 available)
```

### **Scenario 3: No Inventory Available**
```
👤 Customer orders 3 packs
🎯 Priority: yonghoon
📦 Available: 0 of each version (consumed by earlier orders)
⚠️  Result: No cards allocated, falls back to remaining slot filling
```

## 🔧 Integration with Other Rules

### **Full Set Rule:**
- Full set processing still gets 1 of each version
- Pack quantity rule applies to subsequent priorities

### **Version Diversity:**
- Version diversity cards now get `packs_requested` of each version
- Previously got 1 of each version

### **Prioritized Persons:**
- Prioritized persons get `packs_requested` of each version
- Ensures VIP customers get consistent quantities

## 📈 Benefits

1. **Consistency**: Each customer gets the same quantity of each version
2. **Fairness**: No customer gets more of one version than another
3. **Predictability**: Easy to understand allocation logic
4. **Scalability**: Works with any pack size and quantity

## ⚠️ Constraints

1. **Inventory Limits**: Cannot allocate more than available inventory
2. **Total Card Limits**: Cannot exceed `total_cards_needed`
3. **Order Processing**: Later orders may have limited inventory due to earlier allocations

## 🎯 Rule Configuration

```json
{
  "name": "Pack Quantity Per Version",
  "description": "Each order gets quantity of each version equal to their total packs ordered",
  "strategy": "CUSTOM",
  "weight": 5.0,
  "parameters": {
    "quantity_per_version": "packs_requested",
    "apply_to_all_priorities": true,
    "ensure_version_quantity": true
  }
}
```

## 📊 Real-World Example

### **Current Inventory:**
- yonghoon: 4×v1, 4×v2, 4×v3
- harin: 5×v1, 3×v2, 5×v3

### **Order Processing:**
1. **weveteez** (8 packs): Gets 4×v1, 4×v2, 4×v3 (limited by inventory)
2. **valkyrie_trades** (5 packs): Gets 4×v1, 2×v2, 4×v3 (limited by v2 inventory)
3. **wonpilbelievesinyou** (3 packs): No yonghoon available (consumed by weveteez)
4. **mochi** (3 packs): No harin available (consumed by valkyrie_trades)

### **Result:**
- Each customer gets consistent quantities per version
- Inventory constraints are respected
- Later customers get remaining slot filling when priorities unavailable
