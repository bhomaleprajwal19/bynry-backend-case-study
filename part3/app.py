# main.py

from flask import Flask, jsonify
from datetime import datetime, timedelta
from models import db, Product, Warehouse, Inventory, Supplier, Sale

# Setting up the Flask app and configuring the database (SQLite for simplicity)
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stockflow.db'
db.init_app(app)

# A basic route just to check if the server is up
@app.route('/', methods=['GET'])
def index():
    return '<P>Hello, World! part2  </P>'

# Main endpoint to return low-stock alerts for a specific company
@app.route('/api/companies/<int:company_id>/alerts/low-stock', methods=['GET'])
def low_stock_alerts(company_id):
    today = datetime.today().date()
    last_month = today - timedelta(days=30)  # considering sales of the past 30 days

    alerts = []  # this will store all the alerts that need to be returned

    # First, get all the warehouses that belong to the given company
    warehouses = Warehouse.query.filter_by(company_id=company_id).all()

    # Loop through each warehouse to check inventory levels
    for warehouse in warehouses:
        inventory_items = Inventory.query.filter_by(warehouse_id=warehouse.id).all()

        for item in inventory_items:
            product = item.product  # get the product details

            # Get all sales of this product in the last 30 days
            recent_sales = Sale.query.filter(
                Sale.product_id == product.id,
                Sale.sale_date >= last_month
            ).all()

            if not recent_sales:
                continue  # If there are no recent sales, skip this product

            # Calculate average daily sales based on past month
            total_sold = sum(s.quantity_sold for s in recent_sales)
            avg_daily_sales = total_sold / 30 if total_sold else 1  # to avoid division by zero

            # Check if current inventory is below the threshold
            if item.quantity < product.threshold:
                # Estimate how many days are left before stock runs out
                days_until_stockout = int(item.quantity / avg_daily_sales) if avg_daily_sales else 9999

                # Create an alert entry
                alerts.append({
                    "product_id": product.id,
                    "product_name": product.name,
                    "sku": product.sku,
                    "warehouse_id": warehouse.id,
                    "warehouse_name": warehouse.name,
                    "current_stock": item.quantity,
                    "threshold": product.threshold,
                    "days_until_stockout": days_until_stockout,
                    "supplier": {
                        "id": product.supplier.id,
                        "name": product.supplier.name,
                        "contact_email": product.supplier.contact_email
                    }
                })

    # Return all the generated alerts as JSON
    return jsonify({
        "alerts": alerts,
        "total_alerts": len(alerts)
    })

# Entry point to run the app
if __name__ == '__main__':
    app.run(debug=True)
