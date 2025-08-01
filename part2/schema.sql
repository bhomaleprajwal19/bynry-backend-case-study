CREATE TABLE company (
     id SERIAL PRIMARY KEY,
     name VARCHAR(100) UNIQUE NOT NULL
 );
 CREATE TABLE warehouse (
     id SERIAL PRIMARY KEY,
     company_id INTEGER NOT NULL REFERENCES company(id),
     name VARCHAR(100) NOT NULL,
     location VARCHAR(200)
 );
 CREATE TABLE product (
     id SERIAL PRIMARY KEY,
     name VARCHAR(100) NOT NULL,
     sku VARCHAR(50) UNIQUE NOT NULL,
     price FLOAT,
     is_bundle BOOLEAN DEFAULT FALSE
 );
 CREATE TABLE inventory (
     id SERIAL PRIMARY KEY,
     product_id INTEGER NOT NULL REFERENCES product(id),
     warehouse_id INTEGER NOT NULL REFERENCES warehouse(id),
     quantity INTEGER DEFAULT 0,
     UNIQUE(product_id, warehouse_id)
 );
 CREATE TABLE inventory_history (
     id SERIAL PRIMARY KEY,
     product_id INTEGER NOT NULL REFERENCES product(id),
     warehouse_id INTEGER NOT NULL REFERENCES warehouse(id),
     change_type VARCHAR(10) NOT NULL,  -- IN, OUT, ADJUST
     quantity_change INTEGER NOT NULL,
     timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
 );
 CREATE TABLE supplier (
     id SERIAL PRIMARY KEY,
     name VARCHAR(100) UNIQUE NOT NULL
 );
 CREATE TABLE product_supplier (
     id SERIAL PRIMARY KEY,
     product_id INTEGER NOT NULL REFERENCES product(id),
     supplier_id INTEGER NOT NULL REFERENCES supplier(id),
     UNIQUE(product_id, supplier_id)
 );
 CREATE TABLE bundle_item (
     id SERIAL PRIMARY KEY,
     bundle_id INTEGER NOT NULL REFERENCES product(id),
     product_id INTEGER NOT NULL REFERENCES product(id),
     quantity INTEGER NOT NULL,
     UNIQUE(bundle_id, product_id)
 );