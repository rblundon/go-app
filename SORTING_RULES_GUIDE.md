# Sorting Rules System - Implementation Guide

## 🎯 Overview

This guide provides recommendations for storing and wording sorting rules that align order information with inventory to generate optimized pick lists.

## 📊 System Architecture

### Core Components

1. **`sorting_rules.py`** - Rule definitions and management engine
2. **`pick_list_generator.py`** - Pick list generation using rules
3. **`create_pick_list.py`** - Simple interface to create pick lists

### Data Flow

```
Order_Info + Inventory → Sorting Rules Engine → Pick List → Pick_List Sheet
```

## 🔧 Rule Storage Recommendations

### 1. JSON Configuration Files (Recommended)

**Advantages:**
- Human-readable and editable
- Version controllable
- Easy to backup and share
- Supports complex nested parameters

**Example Structure:**
```json
{
  "inventory_strategy": "fcfs",
  "rules": [
    {
      "name": "Order Date Priority",
      "description": "Process older orders first (FIFO)",
      "strategy": "first_in_first_out",
      "weight": 2.0,
      "enabled": true,
      "parameters": {
        "date_field": "Order_Date",
        "ascending": true
      }
    }
  ]
}
```

### 2. Database Storage (For Production)

**Advantages:**
- Multi-user access
- Transaction safety
- Query capabilities
- Audit trails

**Recommended Schema:**
```sql
CREATE TABLE sorting_rules (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    strategy VARCHAR(50),
    weight DECIMAL(5,2),
    enabled BOOLEAN DEFAULT TRUE,
    parameters JSON,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

### 3. Google Sheets Storage (Current Context)

**Advantages:**
- Familiar interface
- Real-time collaboration
- No additional infrastructure

**Recommended Sheet Structure:**
```
Rules_Config Sheet:
| Rule_Name | Description | Strategy | Weight | Enabled | Parameters |
```

## 📝 Rule Wording Recommendations

### 1. Naming Convention

**Format:** `[Category] [Action/Criteria]`

**Examples:**
- ✅ `Order Date Priority` (Clear category + action)
- ✅ `Customer Priority Matching` (Clear purpose)
- ✅ `Low Stock Optimization` (Clear goal)
- ❌ `Rule1` (Not descriptive)
- ❌ `DateSort` (Too abbreviated)

### 2. Description Guidelines

**Structure:** `[Action] [Context] [Purpose]`

**Examples:**
- ✅ `"Process older orders first to maintain fairness"`
- ✅ `"Match customer priorities to maximize satisfaction"`
- ✅ `"Prioritize low-stock items to prevent stockouts"`
- ❌ `"Sorts by date"` (Too brief)
- ❌ `"Does priority stuff"` (Vague)

### 3. Strategy Names

**Use descriptive, standardized names:**

```python
class SortingStrategy(Enum):
    FIFO = "first_in_first_out"
    PRIORITY_BASED = "priority_based"
    INVENTORY_OPTIMIZATION = "inventory_optimization"
    PACK_SIZE_OPTIMIZATION = "pack_size_optimization"
    GEOGRAPHIC = "geographic"
    CUSTOM = "custom"
```

## 🎛️ Rule Configuration Best Practices

### 1. Weight System

**Scale:** 1.0 - 5.0 (1.0 = lowest priority, 5.0 = highest)

**Guidelines:**
- **Critical Business Rules:** 4.0 - 5.0
- **Important Optimizations:** 2.5 - 3.5
- **Nice-to-Have Features:** 1.0 - 2.0

**Example Weights:**
```python
{
    "Customer Priority Matching": 4.0,  # Critical for satisfaction
    "Order Date Priority": 3.0,         # Important for fairness
    "Pack Size Optimization": 2.0,      # Operational efficiency
    "Geographic Sorting": 1.5           # Minor optimization
}
```

### 2. Parameter Structure

**Use nested dictionaries for complex parameters:**

```python
"parameters": {
    "primary_criteria": {
        "field": "Order_Date",
        "direction": "ascending",
        "null_handling": "last"
    },
    "secondary_criteria": {
        "field": "Pack_Requested",
        "direction": "descending"
    },
    "thresholds": {
        "low_stock": 3,
        "high_priority": 1
    }
}
```

### 3. Rule Presets

**Create named presets for common scenarios:**

```python
RULE_PRESETS = {
    "balanced": "Equal weight to customer needs and operations",
    "customer_first": "Prioritize customer satisfaction above all",
    "inventory_optimized": "Focus on inventory turnover and efficiency",
    "simple_fifo": "Basic first-in-first-out processing",
    "rush_orders": "Handle urgent orders with special priority"
}
```

## 🔄 Rule Management Workflow

### 1. Development Cycle

1. **Define Rule** → Create rule with clear name/description
2. **Test Rule** → Run with sample data
3. **Validate Results** → Check pick list output
4. **Adjust Weights** → Fine-tune based on results
5. **Deploy Rule** → Enable in production

### 2. Rule Versioning

**Recommended approach:**
```python
@dataclass
class SortingRule:
    name: str
    version: str = "1.0"  # Add version tracking
    created_by: str = ""
    last_modified: datetime = field(default_factory=datetime.now)
```

### 3. A/B Testing

**Compare rule effectiveness:**
```python
def compare_rule_sets(orders, inventory, rule_set_a, rule_set_b):
    """Compare two rule sets and return metrics"""
    results_a = generate_pick_list(orders, inventory, rule_set_a)
    results_b = generate_pick_list(orders, inventory, rule_set_b)
    
    return {
        "fulfillment_rate": (results_a.fulfilled / results_a.total, 
                            results_b.fulfilled / results_b.total),
        "customer_satisfaction": (results_a.priority_matches, 
                                results_b.priority_matches),
        "operational_efficiency": (results_a.pick_complexity, 
                                 results_b.pick_complexity)
    }
```

## 📋 Recommended Rule Categories

### 1. Order Processing Rules
- **Order Date Priority** - FIFO processing
- **Rush Order Handling** - Expedite urgent orders
- **Batch Size Optimization** - Group similar orders

### 2. Customer Satisfaction Rules
- **Priority Matching** - Match customer preferences
- **Loyalty Tier Processing** - VIP customer priority
- **Substitution Logic** - Handle out-of-stock items

### 3. Inventory Management Rules
- **Low Stock Priority** - Prevent stockouts
- **Expiration Date Priority** - FEFO for perishables
- **Location Optimization** - Minimize pick travel

### 4. Operational Efficiency Rules
- **Pack Size Optimization** - Efficient packing
- **Route Optimization** - Minimize picker travel
- **Batch Processing** - Group similar operations

## 🎯 Implementation Examples

### Example 1: Trading Card Business (Your Use Case)

```python
TRADING_CARD_RULES = {
    "Customer Priority Matching": {
        "weight": 4.0,
        "description": "Match customer's priority list (Priority_1, Priority_2, etc.)",
        "parameters": {
            "priority_fields": ["Priority_1", "Priority_2", "Priority_3", 
                              "Priority_4", "Priority_5", "Priority_6"],
            "exact_match_bonus": 2.0,
            "partial_match_bonus": 1.0
        }
    },
    "Pack Completion Priority": {
        "weight": 3.5,
        "description": "Prioritize orders that can be fully completed",
        "parameters": {
            "completion_bonus": 3.0,
            "partial_penalty": -1.0
        }
    },
    "Card Rarity Balancing": {
        "weight": 2.5,
        "description": "Balance distribution of rare vs common cards",
        "parameters": {
            "rarity_field": "Version",
            "balance_threshold": 0.3
        }
    }
}
```

### Example 2: E-commerce Fulfillment

```python
ECOMMERCE_RULES = {
    "Shipping Deadline Priority": {
        "weight": 5.0,
        "description": "Prioritize orders with tight shipping deadlines",
        "parameters": {
            "deadline_field": "Ship_By_Date",
            "urgency_hours": 24
        }
    },
    "Geographic Clustering": {
        "weight": 2.0,
        "description": "Group orders by shipping zone for efficiency",
        "parameters": {
            "zone_field": "Shipping_Zone",
            "cluster_size": 10
        }
    }
}
```

## 🚀 Getting Started

### 1. Quick Setup

```python
from sorting_rules import create_rules_engine_with_preset
from pick_list_generator import PickListGenerator

# Create generator with balanced rules
generator = PickListGenerator()
pick_list = generator.generate_pick_list("balanced")

# Write to Pick_List sheet
generator.write_pick_list_to_sheet("Pick_List")
```

### 2. Custom Rules

```python
from sorting_rules import SortingRulesEngine, SortingRule, SortingStrategy

# Create custom engine
engine = SortingRulesEngine()

# Add custom rule
custom_rule = SortingRule(
    name="VIP Customer Priority",
    description="Process VIP customers first",
    strategy=SortingStrategy.CUSTOM,
    weight=4.5,
    parameters={"vip_field": "Customer_Tier", "vip_values": ["VIP", "Premium"]}
)

engine.add_rule(custom_rule)
```

### 3. Rule Testing

```python
# Test different presets
presets = ["balanced", "customer_first", "inventory_optimized"]

for preset in presets:
    print(f"Testing {preset} preset:")
    pick_list = generator.generate_pick_list(preset)
    generator.display_pick_list_summary()
```

## 📊 Success Metrics

### Key Performance Indicators (KPIs)

1. **Order Fulfillment Rate** - % of orders completely filled
2. **Customer Satisfaction Score** - Priority match percentage
3. **Inventory Turnover** - How efficiently stock moves
4. **Pick Efficiency** - Time/distance per pick
5. **Stockout Prevention** - Avoided stockout incidents

### Monitoring Dashboard

```python
def generate_pick_list_metrics(pick_list):
    return {
        "total_orders": len(set(item.order_person for item in pick_list)),
        "fulfillment_rate": calculate_fulfillment_rate(pick_list),
        "priority_match_rate": calculate_priority_matches(pick_list),
        "inventory_impact": calculate_inventory_impact(pick_list),
        "operational_complexity": calculate_pick_complexity(pick_list)
    }
```

## 🎉 Conclusion

The sorting rules system provides a flexible, configurable approach to optimizing pick lists. By following these recommendations for storage and wording, you can create a maintainable, scalable system that adapts to changing business needs.

**Key Takeaways:**
- Use descriptive, consistent naming conventions
- Store rules in structured, version-controlled formats
- Create presets for common scenarios
- Monitor and adjust based on performance metrics
- Test rule changes before production deployment
