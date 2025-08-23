# Clean Pick List Format

## 🎯 Overview

The pick list has been redesigned to provide a clean, easy-to-read format with one row per order. Each row shows the person, order details, and the specific card IDs that need to be picked.

## 📋 Format Structure

### Headers
```
Person | Order_Priority | Packs_Requested | Pack_Size | Total_Cards | Card_1 | Card_2 | Card_3 | ... | Card_N
```

### Data Rows
Each row represents one order with:
- **Person**: Customer name
- **Order_Priority**: Order priority number (lower numbers processed first - FIFO)
- **Packs_Requested**: Number of packs ordered
- **Pack_Size**: Cards per pack
- **Total_Cards**: Total cards needed (Packs × Pack_Size)
- **Card_1, Card_2, etc.**: Individual card IDs to pick

## 📊 Example Output

### Before (Detailed Format)
```
Order_Person | Order_Date | Packs_Requested | Pack_Size | Total_Cards_Needed | Card_ID | Card_Name | Card_Version | Quantity_Needed | Quantity_Available | Quantity_Allocated | Priority_Level | Notes
weveteez     | 4          | 8               | 5        | 40                 | ivtradingcard-yonghoon-1 | yonghoon | 1 | 4 | 4 | 4 | 2 | Priority 2: yonghoon
weveteez     | 4          | 8               | 5        | 40                 | ivtradingcard-yonghoon-2 | yonghoon | 2 | 4 | 4 | 4 | 2 | Priority 2: yonghoon
... (many more rows)
```

### After (Clean Format)
```
Person          | Order_Priority | Packs_Requested | Pack_Size | Total_Cards | Card_1                    | Card_2                    | Card_3                    | ... | Card_40
weveteez        | 4              | 8               | 5         | 40          | ivtradingcard-yonghoon-1  | ivtradingcard-yonghoon-1  | ivtradingcard-yonghoon-1  | ... | ivtradingcard-harin-2
valkyrie_trades | 3              | 5               | 5         | 25          | ivtradingcard-harin-3     | ivtradingcard-harin-3     | ivtradingcard-harin-3     | ... | (empty)
```

## 🎯 Benefits

### 1. **Easy to Read**
- One row per order
- Clear card ID columns
- No redundant information

### 2. **Pick-Friendly**
- Card IDs are directly visible
- Easy to scan across columns
- No need to parse complex data

### 3. **Flexible Columns**
- Number of card columns adapts to largest order
- Smaller orders have empty columns
- Consistent structure for all orders

### 4. **Order Information**
- Pack details clearly shown
- Total cards calculated automatically
- Order date for reference

## 📋 Sample Data

### Input Data
```
Order_Info:
- weveteez: 8 packs, priorities: [ot5, yonghoon, kanghyun, giuk, harin, dongmyeong]
- valkyrie_trades: 5 packs, priorities: [harin, ot5]
- wonpilbelievesinyou: 3 packs, priorities: [yonghoon]
- _.__._.mochi._.__._: 3 packs, priorities: [harin]
```

### Output Pick List (Pack Size = 5)
```
Person          | Order_Date | Packs_Requested | Pack_Size | Total_Cards | Card_1                    | Card_2                    | Card_3                    | Card_4                    | Card_5
valkyrie_trades | 3          | 5               | 5         | 25          | ivtradingcard-harin-3     | ivtradingcard-harin-3     | ivtradingcard-harin-3     | ivtradingcard-harin-3     | ivtradingcard-harin-3
weveteez        | 4          | 8               | 5         | 40          | ivtradingcard-yonghoon-1  | ivtradingcard-yonghoon-1  | ivtradingcard-yonghoon-1  | ivtradingcard-yonghoon-1  | ivtradingcard-yonghoon-2
```

## 🔧 Technical Implementation

### Data Grouping
```python
# Group pick list items by order (person + order_date)
orders = {}
for item in self.pick_list:
    order_key = (item.order_person, item.order_date)
    if order_key not in orders:
        orders[order_key] = {
            'person': item.order_person,
            'order_date': item.order_date,
            'packs_requested': item.packs_requested,
            'pack_size': item.pack_size,
            'total_cards_needed': item.total_cards_needed,
            'cards': []
        }
    
    # Add cards based on quantity allocated
    for _ in range(item.quantity_allocated):
        orders[order_key]['cards'].append(item.card_id)
```

### Dynamic Column Generation
```python
# Create headers
max_cards = max(len(order['cards']) for order in orders.values()) if orders else 0
headers = ['Person', 'Order_Date', 'Packs_Requested', 'Pack_Size', 'Total_Cards']

# Add card column headers
for i in range(max_cards):
    headers.append(f'Card_{i+1}')
```

## 🚀 Usage

### Generate Clean Pick List
```bash
# Interactive mode
python create_pick_list.py

# Test mode
python test_clean_pick_list.py
```

### Output Options
1. **Write to Google Sheets**: Creates "Pick_List" sheet
2. **Display in Console**: Shows formatted output
3. **Export Data**: Raw data for manual processing

## 📊 Advantages Over Previous Format

| Aspect | Previous Format | Clean Format |
|--------|----------------|--------------|
| **Rows per Order** | Multiple (one per card type) | One |
| **Card Information** | Scattered across rows | All in one row |
| **Readability** | Complex, detailed | Simple, clear |
| **Pick Efficiency** | Need to scan multiple rows | Scan one row |
| **Column Count** | Fixed (13 columns) | Dynamic (5 + card columns) |
| **Data Redundancy** | High (repeated order info) | Low (order info once) |

## 🎉 Summary

The clean pick list format provides:
- ✅ **One row per order** for easy scanning
- ✅ **Card IDs in columns** for direct picking
- ✅ **Flexible column count** based on largest order
- ✅ **Clear order information** (packs, sizes, totals)
- ✅ **Pick-friendly layout** for warehouse operations
- ✅ **Reduced complexity** compared to detailed format

This format is ideal for actual picking operations where workers need to quickly identify which cards to pick for each order.
