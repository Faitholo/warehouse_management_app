import sys
import os
import csv
import re
import unicodedata
from datetime import datetime

CSV_FILE = 'warehouse.csv'
FIELDS = ['ID', 'Item Name', 'Quantity', 'Date', 'Time', 'Operation', 'Operated By']

CONFIG = {
    'max_quantity': 999999,
    'min_quantity': 1,
    'duplicate_name_warning': True,
    'min_date': '2020-01-01',
}

def initialize_warehouse():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(FIELDS)

def generate_id():
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='r') as file:
            reader = csv.DictReader(file)
            ids = [int(row['ID']) for row in reader if row['ID'].isdigit()]
            return str(max(ids) + 1) if ids else "1"
    return "1"

def sanitize_text(text):
    """Sanitize text input to prevent CSV injection and normalize unicode"""
    if not text:
        return text
    
    original_text = text
    
    dangerous_chars = ['=', '+', '-', '@', '\t', '\r', '\n']
    for char in dangerous_chars:
        if text.startswith(char):
            text = "'" + text 
            break
    
    text = unicodedata.normalize('NFKC', text)
    
    text = ''.join(char for char in text if unicodedata.category(char)[0] != 'C' or char in ' \t\n')
    
    return text.strip(), original_text

def validate_item_name(item_name):
    """Enhanced validation for item names"""
    if not item_name or not item_name.strip():
        return False, "Item name cannot be empty."
    
    sanitized_text, original_text = sanitize_text(item_name)
    
    if re.match(r'^[\s\-_\.]+$', original_text.strip()):
        return False, "Item name cannot contain only special characters."
    
    return True, sanitized_text

def validate_quantity(quantity_str):
    """Enhanced validation for quantity"""
    if not quantity_str or not quantity_str.strip():
        return False, "Quantity must be a positive number."
    
    if '.' in quantity_str:
        return False, "Quantity must be a non decimal number."
    
    try:
        quantity = int(quantity_str)
    except ValueError:
        return False, "Quantity must be a positive number."
    
    if quantity <= 0:
        return False, "Quantity must be a positive number."
    
    if quantity > CONFIG['max_quantity']:
        return False, f"Quantity cannot exceed {CONFIG['max_quantity']}."
    
    return True, str(quantity)

def validate_operation(operation):
    """Enhanced validation for operation types"""
    if not operation or not operation.strip():
        return False, "Operation cannot be empty."
    
    sanitized_result = sanitize_text(operation)
    if isinstance(sanitized_result, tuple):
        operation = sanitized_result[0]
    else:
        operation = sanitized_result
    
    operation = operation.upper()
    
    return True, operation

def validate_operated_by(operated_by):
    """Enhanced validation for operated by field"""
    if not operated_by or not operated_by.strip():
        return False, "Operated by cannot be empty."
    
    sanitized_result = sanitize_text(operated_by)
    if isinstance(sanitized_result, tuple):
        sanitized_text, original_text = sanitized_result
    else:
        sanitized_text = sanitized_result
        original_text = operated_by
    
    if not re.match(r"^[a-zA-Z\s\-'\.]+$", sanitized_text):
        return False, "Operated by can only contain letters, spaces, hyphens, and apostrophes."
    
    return True, sanitized_text

def validate_date(date_str):
    """Enhanced date validation"""
    if not date_str or not date_str.strip():
        return False, "Date cannot be empty."
    
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return False, "Date is not valid. Use the format YYYY-MM-DD."
    
    min_date = datetime.strptime(CONFIG['min_date'], "%Y-%m-%d")
    if date_obj < min_date:
        return False, f"Date cannot be earlier than {CONFIG['min_date']}."
    
    return True, date_str

def validate_time(time_str):
    """Enhanced time validation"""
    if not time_str or not time_str.strip():
        return False, "Time cannot be empty."
    
    try:
        datetime.strptime(time_str, "%H:%M")
    except ValueError:
        return False, "Time is not valid. Use the format HH:MM (24 hour clock)."
    
    return True, time_str

def check_duplicate_item_name(item_name, exclude_id=None):
    """Check for duplicate item names and provide warning"""
    if not CONFIG['duplicate_name_warning']:
        return False, ""
    
    if not os.path.exists(CSV_FILE):
        return False, ""
    
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if (row['Item Name'].lower() == item_name.lower() and 
                (exclude_id is None or row['ID'] != exclude_id)):
                return True, f"WARNING: An item with name '{row['Item Name']}' already exists (ID: {row['ID']})."
    
    return False, ""

def print_create_success(row):
    print("Item successfully created:")
    print(f"ID: {row['ID']}")
    print(f"Item name: {row['Item Name']}")
    print(f"Quantity: {row['Quantity']}")
    print(f"Operation: {row['Operation']}")
    print(f"Operated by: {row['Operated By']}")
    print(f"Date: {row['Date']}")
    print(f"Time: {row['Time']}")

def print_update_success(row):
    print(f"Item with the ID {row['ID']} has been updated successfully:")
    print(f"ID: {row['ID']}")
    print(f"Item name: {row['Item Name']}")
    print(f"Quantity: {row['Quantity']}")
    print(f"Operation: {row['Operation']}")
    print(f"Operated by: {row['Operated By']}")
    print(f"Date: {row['Date']}")
    print(f"Time: {row['Time']}")

def print_delete_success(row):
    print("The following entry has been deleted successfully:")
    print(f"ID: {row['ID']}")
    print(f"Item name: {row['Item Name']}")
    print(f"Quantity: {row['Quantity']}")
    print(f"Operation: {row['Operation']}")
    print(f"Operated by: {row['Operated By']}")
    print(f"Date: {row['Date']}")
    print(f"Time: {row['Time']}")

def error(msg):
    print(msg)
    sys.exit(0)

def create_entry(args):
    if len(args) < 6:
        error("ERROR: Provide all required fields. Use <item_name>, <quantity> <operation> <operated_by> <date> <time>.")
    
    item_name = args[1] if len(args) > 1 else ""
    quantity = args[2] if len(args) > 2 else ""
    operation = args[3] if len(args) > 3 else ""
    operated_by = args[4] if len(args) > 4 else ""
    date = args[5] if len(args) > 5 else ""
    time = args[6] if len(args) > 6 else ""
    
    if item_name == "":
        error("ERROR: Item name cannot be empty.")
    
    valid, result = validate_item_name(item_name)
    if not valid:
        error(f"ERROR: {result}")
    item_name = result
    
    if not quantity or not operation or not operated_by:
        error("ERROR: Provide all required fields. Use <item_name>, <quantity> <operation> <operated_by> <date> <time>.")
    
    duplicate, warning = check_duplicate_item_name(item_name)
    if duplicate:
        print(warning)
    
    valid, result = validate_quantity(quantity)
    if not valid:
        error(f"ERROR: {result}")
    quantity = result
    
    valid, result = validate_operation(operation)
    if not valid:
        error(f"ERROR: {result}")
    operation = result
    
    valid, result = validate_operated_by(operated_by)
    if not valid:
        error(f"ERROR: {result}")
    operated_by = result
    
    if not date or not time:
        error("ERROR: Provide all required fields. Use <item_name>, <quantity> <operation> <operated_by> <date> <time>.")
    else:
        valid, result = validate_date(date)
        if not valid:
            error(f"ERROR: {result}")
        
        valid, result = validate_time(time)
        if not valid:
            error(f"ERROR: {result}")
    
    item_id = generate_id()
    with open(CSV_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([item_id, item_name, quantity, date, time, operation, operated_by])
    
    row = {
        'ID': item_id,
        'Item Name': item_name,
        'Quantity': quantity,
        'Date': date,
        'Time': time,
        'Operation': operation,
        'Operated By': operated_by
    }
    print_create_success(row)

def update_entry(args):
    if len(args) != 4:
        error("ERROR: Provide all required fields. Use <id> <item_name|quantity|operation|operated_by|date|time> <value>")
    
    item_id, field, value = args[1:4]
    
    if not item_id or not item_id.isdigit():
        error("ERROR: Invalid ID provided")
    
    if not field:
        error("ERROR: Provide all required fields. Use <id> <item_name|quantity|operation|operated_by|date|time> <value>")
    
    if field not in ["item_name", "quantity", "operation", "operated_by", "date", "time"]:
        error("ERROR: Provide all required fields. Use <id> <item_name|quantity|operation|operated_by|date|time> <value>")
    
    if field != "item_name" and not value:
        error("ERROR: Provide all required fields. Use <id> <item_name|quantity|operation|operated_by|date|time> <value>")  
    if field == "item_name" and value == "":
        error("ERROR: Item name cannot be empty.")
    if field == "item_name":
        if value == "":
            error("ERROR: Item name cannot be empty.")
        valid, result = validate_item_name(value)
        if not valid:
            error(f"ERROR: {result}")
        value = result
        duplicate, warning = check_duplicate_item_name(value, item_id)
        if duplicate:
            print(warning)
    
    elif field == "quantity":
        valid, result = validate_quantity(value)
        if not valid:
            error(f"ERROR: {result}")
        value = result
    
    elif field == "operation":
        valid, result = validate_operation(value)
        if not valid:
            error(f"ERROR: {result}")
        value = result
    
    elif field == "operated_by":
        valid, result = validate_operated_by(value)
        if not valid:
            error(f"ERROR: {result}")
        value = result
    
    elif field == "date":
        valid, result = validate_date(value)
        if not valid:
            error(f"ERROR: {result}")
    
    elif field == "time":
        valid, result = validate_time(value)
        if not valid:
            error(f"ERROR: {result}")
    
    updated = False
    rows = []
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['ID'] == item_id:
                updated = True
                if field == "item_name":
                    row["Item Name"] = value
                elif field == "quantity":
                    row["Quantity"] = value
                elif field == "operation":
                    row["Operation"] = value
                elif field == "operated_by":
                    row["Operated By"] = value
                elif field == "date":
                    row["Date"] = value
                elif field == "time":
                    row["Time"] = value
                print_update_success(row)
            rows.append(row)
    
    if not updated:
        error("ERROR: Invalid ID provided")
    
    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

def delete_entry(args):
    if len(args) != 2:
        error("ERROR: Invalid ID provided")
    
    item_id = args[1]
    if not item_id or not item_id.isdigit():
        error("ERROR: Invalid ID provided")
    
    deleted = False
    rows = []
    deleted_row = None
    with open(CSV_FILE, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['ID'] == item_id:
                deleted = True
                deleted_row = row
            else:
                rows.append(row)
    
    if not deleted:
        error("ERROR: Invalid ID provided")
    
    with open(CSV_FILE, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    
    print_delete_success(deleted_row)

def main():
    initialize_warehouse()
    args = sys.argv
    if len(args) < 2:
        error("ERROR: Invalid command provided. Use <create>, <update>, or <delete>.")
    
    command = args[1].lower()
    if command == "create":
        create_entry(args[1:])
    elif command == "update":
        update_entry(args[1:])
    elif command == "delete":
        delete_entry(args[1:])
    else:
        error("ERROR: Invalid command provided. Use <create>, <update>, or <delete>.")

if __name__ == "__main__":
    main()