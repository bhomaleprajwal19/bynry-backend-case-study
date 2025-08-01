

## Part 1: Code Review & Debugging

###  Issues Identified

1. **Missing Field Validation**
   - Fields like `name`, `sku`, `price`, `warehouse_id` not validated.
   - **Impact**: Missing or null values may crash the app or result in bad data.

2. **No SKU Uniqueness Check**
   - Business rule: SKU must be globally unique.
   - **Impact**: Duplicate SKUs would corrupt lookup behavior.

3. **Invalid Price Type**
   - Price may be decimal, but no float conversion or validation.
   - **Impact**: May crash on non-numeric input or silently accept strings.

4. **Improper Transactional Handling**
   - Product and Inventory created in separate commits.
   - **Impact**: If inventory fails, product still persists.

5. **Hardcoded Assumptions**
   - Assumes all fields exist in the JSON and are properly typed.
   - **Impact**: JSON parsing or DB errors in production.


###  Fixed Version


@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json or {}
    required_fields = ['name', 'sku', 'price', 'warehouse_id', 'initial_quantity']
    missing = [field for field in required_fields if field not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        if Product.query.filter_by(sku=data['sku']).first():
            return jsonify({"error": "SKU already exists"}), 409

        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=float(data['price'])  # Ensure decimal
        )
        db.session.add(product)
        db.session.flush()  # Get product.id before committing

        inventory = Inventory(
            product_id=product.id,
            warehouse_id=data['warehouse_id'],
            quantity=data['initial_quantity']
        )
        db.session.add(inventory)

        db.session.commit()
        return jsonify({"message": "Product created", "product_id": product.id}), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database constraint failed"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Internal error", "details": str(e)}), 500



## Part 2:Database Design
**DDL**

## Explanation of Design Decisions

### 🔹 Normalization

- The schema is normalized to avoid data redundancy.
- Separate tables for `company`, `warehouse`, `product`, `supplier` to maintain clean, relational integrity.

### 🔹 Constraints

- **Primary Keys**: Used `SERIAL PRIMARY KEY` for all tables for easy indexing and identity.
- **Foreign Keys**: Maintain data integrity and support cascading relationships between product/warehouse/supplier.
- **UNIQUE Constraints**:
  - `product.sku` ensures each product has a globally unique SKU.
  - `bundle_item (bundle_id, product_id)` to avoid duplicates in a bundle.
  - `inventory (product_id, warehouse_id)` ensures one inventory record per product per warehouse.
- **NOT NULL** constraints on required fields ensure data completeness.

### 🔹 Indexing

- Primary keys and unique keys are **automatically indexed** by PostgreSQL.
- Composite keys (like `product_id + warehouse_id`) also ensure efficient lookups in `inventory` and `product_supplier`.

### 🔹 Inventory History

- `inventory_history` table tracks all inventory changes with timestamp and change type.
- This enables full audit logging of stock movement.

### Bundle Design

- Bundles are marked in `product.is_bundle = TRUE`.
- All bundle relationships are stored in `bundle_item`, which links parent bundle to child items with quantity.
- Prevents circular or nested references by business logic.

### 🔹 Scalability

- Easily extendable:
  - Add `price_history` table
  - Add `user_roles` or `company_user` mapping
  - Add multi-warehouse tracking per product

### 🔹 Data Accuracy

- The model prevents duplicates, maintains references, and keeps data clean through constraints.




## Questions for the Product Team (Gaps Identified)

1. **Inventory History Types**: Can `change_type` only be `IN`, `OUT`, or `ADJUST`, or are there other types like `RETURN`, `DAMAGE`, etc.?

2. **Product Bundles**:
   - Can bundles contain other bundles (nested bundles)?
   - Are bundles treated as separate products in sales/inventory or only logical groupings?

3. **Supplier Information**:
   - Do we need to store additional supplier data (contact, address, etc.)?
   - Can a supplier provide only bundles or only individual products?

4. **Company and Warehouse Relation**:
   - Can one warehouse belong to multiple companies in the future?
   - Are there plans to support multi-tenancy for companies?


5. **Stock Thresholds**:
   - Is there a minimum quantity threshold per product to alert for low stock?
   - If yes, should it be stored in the product table or warehouse-specific?




##  Part 3: Low Stock Alerts API

**Logic Summary**
For each warehouse of a company:

Get all products with recent sales (last 30 days).

Calculate average daily sales.

If inventory.quantity < product.threshold, estimate stockout date.

Return alert object with supplier and warehouse info.


## Requirements of part1 and part3

- Flask
- lask_SQLAlchemy
- python -m venv venv
- run main/app.py 
- run start/init.py 
