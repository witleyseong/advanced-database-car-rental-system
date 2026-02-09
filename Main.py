import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from PIL import Image, ImageTk
import hashlib
import xml.etree.ElementTree as ET
import os

# --- Connect to the database ---
conn = sqlite3.connect("Rental_Car.db")
c = conn.cursor()


# --- Email Encryption Function ---
def encrypt_email(email):
    return hashlib.sha256(email.encode()).hexdigest()


# --- Image Load Helper ---
def load_image_from_path(path):
    with open(path, 'rb') as file:
        return file.read()


# --- XML Export for Full Rentals Report ---
def export_rental_xml():
    try:
        c.execute("""
            SELECT r.Rental_ID, cu.First_Name || ' ' || cu.Last_Name, b.Branch_Name, cm.Model_Name, 
                   cb.Brand_Name, r.Rental_Start, r.Rental_End, r.Rental_Status
            FROM Rental r
            JOIN Customer cu ON r.Customer_ID = cu.Customer_ID
            JOIN Car c ON r.Car_ID = c.Car_ID
            JOIN Car_Model cm ON c.Model_ID = cm.Model_ID
            JOIN Car_Brand cb ON cm.Brand_ID = cb.Brand_ID
            JOIN Branch b ON r.Branch_ID = b.Branch_ID
        """)
        rows = c.fetchall()
        root = ET.Element("Rentals")
        for row in rows:
            rental = ET.SubElement(root, "Rental")
            ET.SubElement(rental, "Rental_ID").text = str(row[0])
            ET.SubElement(rental, "Customer").text = row[1]
            ET.SubElement(rental, "Branch").text = row[2]
            ET.SubElement(rental, "CarModel").text = row[3]
            ET.SubElement(rental, "Brand").text = row[4]
            ET.SubElement(rental, "Start").text = row[5]
            ET.SubElement(rental, "End").text = row[6]
            ET.SubElement(rental, "Rental_Status").text = row[7]
        ET.ElementTree(root).write("rental_report.xml")
        messagebox.showinfo("Success", "Rental report exported as XML.")
    except Exception as e:
        messagebox.showerror("Error", str(e))


# --- XML Modification ---
def modify_rental_xml():
    try:
        tree = ET.parse("rental_report.xml")
        root = tree.getroot()
        for rental in root.findall('Rental'):
            status = rental.find('Rental_Status')
            if status is not None:
                status.text = "Closed"
        tree.write("rental_report_modified.xml")
        messagebox.showinfo("Success", "Rental XML modified and saved.")
    except Exception as e:
        messagebox.showerror("XML Error", str(e))


root = tk.Tk()
root.title("Car Rental - Database Management")
root.geometry("1200x700")

notebook = ttk.Notebook(root)
notebook.pack(fill='both', expand=True)

tabs = {}
tables = {
    "Customer": ["Customer_ID", "First_Name", "Last_Name", "Email", "Phone_Number", "Address"],
    "Rental": ["Rental_ID", "Customer_ID", "Car_ID", "Rental_Start", "Rental_End", "Branch_ID", "Rental_Status"],
    "Payment_Table": ["Payment_ID", "Rental_ID", "Amount", "Payment_Method", "Status", "Payment_Date"],
    "Car": ["Car_ID", "Model_ID", "Transmission_ID", "Seats", "Availability", "Branch_ID"],
    "Branch": ["Branch_ID", "Branch_Name", "Address", "City", "Postal_Code"],
    "Employee": ["Employee_ID", "First_Name", "Last_Name", "Role", "Branch_ID"],
    "Insurance": ["Insurance_ID", "Insurance_Type", "Cost_Per_Day"],
    "Extras": ["Extra_ID", "Extra_Name", "Cost"]
}


def create_form_and_table(tab_name, fields):
    frame = ttk.Frame(notebook)
    notebook.add(frame, text=tab_name)
    tabs[tab_name] = frame

    form_frame = tk.Frame(frame)
    form_frame.pack(side=tk.TOP, pady=10)
    entries = {}

    # Store image data in a hidden entry if it's the Customer tab
    if tab_name == "Customer":
        entries["__image_data__"] = None

    def upload_image():
        # Load and store image binary data
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if path:
            entries["__image_data__"] = load_image_from_path(path)
            messagebox.showinfo("Image Upload", "Image loaded successfully.")

    for i, field in enumerate(fields):
        tk.Label(form_frame, text=field).grid(row=i, column=0)
        entry = ttk.Entry(form_frame)
        entry.grid(row=i, column=1, padx=10, pady=3)
        entries[field] = entry

    if tab_name == "Customer":
        tk.Button(form_frame, text="Upload Image", command=upload_image).grid(row=len(fields), column=0, columnspan=2,
                                                                              pady=5)

    btn_frame = tk.Frame(frame)
    btn_frame.pack()

    def insert_data():
        values = []
        placeholders = []
        cols = []

        for key, entry in entries.items():
            if key.startswith("__"):
                continue  # skip hidden/internal entries
            if not entry.get():
                messagebox.showerror("Validation Error", f"{key} cannot be empty.")
                return
            if key == "Email" and tab_name == "Customer":
                values.append(encrypt_email(entry.get()))
            else:
                values.append(entry.get())
            cols.append(key)
            placeholders.append("?")

        if tab_name == "Customer":
            # Add image field manually
            cols.append("Image")
            values.append(entries["__image_data__"])
            placeholders.append("?")

        query = f"INSERT INTO {tab_name} ({', '.join(cols)}) VALUES ({', '.join(placeholders)})"
        try:
            c.execute(query, values)
            conn.commit()
            load_table_data()
        except Exception as e:
            messagebox.showerror("Insert Error", str(e))

    def update_data():
        selected = tree.focus()
        if not selected:
            return
        row_id = tree.item(selected)['values'][0]
        set_parts = []
        values = []

        for key, entry in entries.items():
            if key != fields[0] and not key.startswith("__"):
                if not entry.get():
                    messagebox.showerror("Validation Error", f"{key} cannot be empty.")
                    return
                if key == "Email" and tab_name == "Customer":
                    values.append(encrypt_email(entry.get()))
                else:
                    values.append(entry.get())
                set_parts.append(f"{key} = ?")
        values.append(row_id)

        query = f"UPDATE {tab_name} SET {', '.join(set_parts)} WHERE {fields[0]} = ?"
        try:
            c.execute(query, values)
            conn.commit()
            load_table_data()
        except Exception as e:
            messagebox.showerror("Update Error", str(e))

    def delete_data():
        selected = tree.focus()
        if not selected:
            return
        row_id = tree.item(selected)['values'][0]
        try:
            c.execute(f"DELETE FROM {tab_name} WHERE {fields[0]} = ?", (row_id,))
            conn.commit()
            load_table_data()
        except Exception as e:
            messagebox.showerror("Delete Error", str(e))

    def load_table_data():
        for item in tree.get_children():
            tree.delete(item)
        try:
            c.execute(f"SELECT * FROM {tab_name}")
            for row in c.fetchall():
                tree.insert('', 'end', values=row)
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    # Buttons
    tk.Button(btn_frame, text="Insert", width=15, command=insert_data).grid(row=0, column=0, padx=5, pady=5)
    tk.Button(btn_frame, text="Update", width=15, command=update_data).grid(row=0, column=1, padx=5, pady=5)
    tk.Button(btn_frame, text="Delete", width=15, command=delete_data).grid(row=0, column=2, padx=5, pady=5)

    if tab_name == "Rental":
        tk.Button(btn_frame, text="Export Rentals XML", width=20, command=export_rental_xml).grid(row=0, column=3,
                                                                                                  padx=5)
        tk.Button(btn_frame, text="Modify Rentals XML", width=20, command=modify_rental_xml).grid(row=0, column=4,
                                                                                                  padx=5)

    tree = ttk.Treeview(frame, columns=fields, show='headings')
    for col in fields:
        tree.heading(col, text=col)
        tree.column(col, anchor="center")
    tree.pack(fill='both', expand=True)
    load_table_data()


# Create tabs for each table
for table, fields in tables.items():
    create_form_and_table(table, fields)

root.mainloop()
conn.close()
