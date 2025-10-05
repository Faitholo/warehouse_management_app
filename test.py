import os
import csv
import sys
import re
from datetime import datetime, timedelta
import subprocess
import pytest

SOLUTION = os.path.join(os.path.dirname(__file__), "solution.py")
CSV_FILE = os.path.join(os.path.dirname(__file__), "warehouse.csv")

@pytest.fixture(autouse=True)
def clean_csv():
    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)
    yield
    if os.path.exists(CSV_FILE):
        os.remove(CSV_FILE)

def run_cli(args):
    cmd = [sys.executable, SOLUTION] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout

def read_csv():
    if not os.path.exists(CSV_FILE):
        return []
    with open(CSV_FILE) as f:
        return list(csv.DictReader(f))

def assert_create_success(out, id_, item_name, quantity, operation, operated_by, date, time):
    assert "Item successfully created:" in out
    assert f"ID: {id_}" in out
    assert f"Item name: {item_name}" in out
    assert f"Quantity: {quantity}" in out
    assert f"Operation: {operation}" in out
    assert f"Operated by: {operated_by}" in out
    assert f"Date: {date}" in out
    assert f"Time: {time}" in out

def assert_update_success(out, id_, item_name, quantity, operation, operated_by, date, time):
    assert f"Item with the ID {id_} has been updated successfully:" in out
    assert f"ID: {id_}" in out
    assert f"Item name: {item_name}" in out
    assert f"Quantity: {quantity}" in out
    assert f"Operation: {operation}" in out
    assert f"Operated by: {operated_by}" in out
    assert f"Date: {date}" in out
    assert f"Time: {time}" in out

def assert_delete_success(out, id_, item_name, quantity, operation, operated_by, date, time):
    assert "The following entry has been deleted successfully:" in out
    assert f"ID: {id_}" in out
    assert f"Item name: {item_name}" in out
    assert f"Quantity: {quantity}" in out
    assert f"Operation: {operation}" in out
    assert f"Operated by: {operated_by}" in out
    assert f"Date: {date}" in out
    assert f"Time: {time}" in out

def test_create_entry_success():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    assert_create_success(out, "1", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30")
    rows = read_csv()
    assert len(rows) == 1
    row = rows[0]
    assert row["ID"] == "1"
    assert row["Item Name"] == "Widget"
    assert row["Quantity"] == "10"
    assert row["Operation"] == "IN"
    assert row["Operated By"] == "Alice"
    assert row["Date"] == "2025-09-27"
    assert row["Time"] == "09:30"

def test_create_missing_fields():
    out = run_cli(["create", "Widget", "", "IN", "Alice", "2025-09-27", "09:30"])
    assert "ERROR: Provide all required fields. Use <item_name>, <quantity> <operation> <operated_by> <date> <time>." in out

def test_create_missing_arguments():
    out = run_cli(["create", "Widget", "10", "IN"])
    assert "ERROR: Provide all required fields. Use <item_name>, <quantity> <operation> <operated_by> <date> <time>." in out

def test_create_invalid_date():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2025-99-99", "09:30"])
    assert "ERROR: Date is not valid. Use the format YYYY-MM-DD." in out

def test_create_invalid_time():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "99:99"])
    assert "ERROR: Time is not valid. Use the format HH:MM (24 hour clock)." in out

def test_create_non_numeric_quantity():
    out = run_cli(["create", "Widget", "ten", "IN", "Alice", "2025-09-27", "09:30"])
    assert "ERROR: Quantity must be a positive number." in out

def test_create_float_numeric_quantity():
    out = run_cli(["create", "Widget", "10.5", "IN", "Alice", "2025-09-27", "09:30"])
    assert "ERROR: Quantity must be a non decimal number." in out

def test_create_negative_numeric_quantity():
    out = run_cli(["create", "Widget", "-10", "IN", "Alice", "2025-09-27", "09:30"])
    assert "ERROR: Quantity must be a positive number." in out

def test_create_zero_numeric_quantity():
    out = run_cli(["create", "Widget", "0", "IN", "Alice", "2025-09-27", "09:30"])
    assert "ERROR: Quantity must be a positive number." in out

def test_id_uniqueness():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    run_cli(["create", "Gadget", "5", "OUT", "Bob", "2025-09-27", "09:31"])
    rows = read_csv()
    assert rows[0]["ID"] == "1"
    assert rows[1]["ID"] == "2"

@pytest.mark.parametrize("field,value,column", [
    ("item_name", "NewWidget", "Item Name"),
    ("quantity", "99", "Quantity"),
    ("operation", "OUT", "Operation"),
    ("operated_by", "Charlie", "Operated By"),
    ("date", "2025-09-28", "Date"),
    ("time", "10:30", "Time"),
])
def test_update_entry(field, value, column):
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", field, value])
    row = read_csv()[0]
    assert row[column] == value
    assert_update_success(
        out,
        "1",
        row["Item Name"],
        row["Quantity"],
        row["Operation"],
        row["Operated By"],
        row["Date"],
        row["Time"]
    )

def test_update_missing_fields():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "item_name", ""])
    assert "ERROR: Item name cannot be empty." in out

def test_update_missing_arguments():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "item_name"])
    assert "ERROR: Provide all required fields. Use <id> <item_name|quantity|operation|operated_by|date|time> <value>" in out

def test_update_wrong_arguments():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "item_image", "red"])
    assert "ERROR: Provide all required fields. Use <id> <item_name|quantity|operation|operated_by|date|time> <value>" in out

def test_update_invalid_id():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "999", "quantity", "20"])
    assert "ERROR: Invalid ID provided" in out

def test_update_empty_id():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "", "quantity", "20"])
    assert "ERROR: Invalid ID provided" in out

def test_update_invalid_date():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "date", "2025-99-99"])
    assert "ERROR: Date is not valid. Use the format YYYY-MM-DD." in out

def test_update_invalid_time():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "time", "99:99"])
    assert "ERROR: Time is not valid. Use the format HH:MM (24 hour clock)." in out

def test_update_non_numeric_quantity():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "quantity", "ten"])
    assert "ERROR: Quantity must be a positive number." in out

def test_update_negative_numeric_quantity():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "quantity", "-25"])
    assert "ERROR: Quantity must be a positive number." in out

def test_update_zero_numeric_quantity():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "quantity", "0"])
    assert "ERROR: Quantity must be a positive number." in out

def test_update_float_numeric_quantity():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["update", "1", "quantity", "10.5"])
    assert "ERROR: Quantity must be a non decimal number." in out

def test_delete_entry_success():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    run_cli(["create", "Gadget", "5", "OUT", "Bob", "2025-09-27", "09:31"])
    out = run_cli(["delete", "1"])
    assert_delete_success(out, "1", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30")
    rows = read_csv()
    assert len(rows) == 1
    row = rows[0]
    assert row["ID"] == "2"
    assert row["Item Name"] == "Gadget"
    assert row["Quantity"] == "5"
    assert row["Operation"] == "OUT"
    assert row["Operated By"] == "Bob"
    assert row["Date"] == "2025-09-27"
    assert row["Time"] == "09:31"

def test_delete_invalid_id():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["delete", "999"])
    assert "ERROR: Invalid ID provided" in out

def test_delete_empty_id():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["delete", ""])
    assert "ERROR: Invalid ID provided" in out

def test_delete_missing_arguments():
    run_cli(["create", "Widget", "10", "IN", "Alice", "2025-09-27", "09:30"])
    out = run_cli(["delete"])
    assert "ERROR: Invalid ID provided" in out

def test_no_command():
    out = run_cli([])
    assert "ERROR: Invalid command provided. Use <create>, <update>, or <delete>." in out

def test_invalid_command():
    out = run_cli(["invalid"])
    assert "ERROR: Invalid command provided. Use <create>, <update>, or <delete>." in out

def test_create_time_valid_formats():
    valid_times = ["00:00", "12:30", "23:59"]
    for i, time in enumerate(valid_times, 1):
        out = run_cli(["create", f"Widget{i}", "10", "IN", "Alice", "2024-09-27", time])
        assert "Item successfully created:" in out

def test_create_time_invalid_hour():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2024-09-27", "24:00"])
    assert "ERROR: Time is not valid. Use the format HH:MM (24 hour clock)." in out

def test_create_time_invalid_minute():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2024-09-27", "12:60"])
    assert "ERROR: Time is not valid. Use the format HH:MM (24 hour clock)." in out

def test_create_item_name_empty():
    out = run_cli(["create", "", "10", "IN", "Alice", "2024-09-27", "09:30"])
    assert "ERROR: Item name cannot be empty." in out

def test_create_item_name_whitespace_only():
    out = run_cli(["create", "   ", "10", "IN", "Alice", "2024-09-27", "09:30"])
    assert "ERROR: Item name cannot be empty." in out

def test_create_item_name_only_special_chars():
    out = run_cli(["create", "---", "10", "IN", "Alice", "2024-09-27", "09:30"])
    assert "ERROR: Item name cannot contain only special characters." in out

def test_create_item_name_only_underscores():
    out = run_cli(["create", "___", "10", "IN", "Alice", "2024-09-27", "09:30"])
    assert "ERROR: Item name cannot contain only special characters." in out

def test_create_item_name_only_dots():
    out = run_cli(["create", "...", "10", "IN", "Alice", "2024-09-27", "09:30"])
    assert "ERROR: Item name cannot contain only special characters." in out

def test_create_quantity_minimum_valid():
    out = run_cli(["create", "Widget", "1", "IN", "Alice", "2024-09-27", "09:30"])
    assert "Item successfully created:" in out
    rows = read_csv()
    assert rows[0]["Quantity"] == "1"

def test_create_quantity_maximum_valid():
    out = run_cli(["create", "Widget", "999999", "IN", "Alice", "2024-09-27", "09:30"])
    assert "Item successfully created:" in out
    rows = read_csv()
    assert rows[0]["Quantity"] == "999999"

def test_create_quantity_exceeds_maximum():
    out = run_cli(["create", "Widget", "1000000", "IN", "Alice", "2024-09-27", "09:30"])
    assert "ERROR: Quantity cannot exceed 999999." in out

def test_create_date_leap_year_valid():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2024-02-29", "09:30"])
    assert "Item successfully created:" in out

def test_create_date_non_leap_year_invalid():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2023-02-29", "09:30"])
    assert "ERROR: Date is not valid. Use the format YYYY-MM-DD." in out

def test_create_date_invalid_day_in_month():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2024-04-31", "09:30"])
    assert "ERROR: Date is not valid. Use the format YYYY-MM-DD." in out

def test_create_date_invalid_month():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2024-13-01", "09:30"])
    assert "ERROR: Date is not valid. Use the format YYYY-MM-DD." in out

def test_create_date_minimum_valid():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2020-01-01", "09:30"])
    assert "Item successfully created:" in out

def test_create_date_before_minimum():
    out = run_cli(["create", "Widget", "10", "IN", "Alice", "2019-12-31", "09:30"])
    assert "ERROR: Date cannot be earlier than 2020-01-01." in out