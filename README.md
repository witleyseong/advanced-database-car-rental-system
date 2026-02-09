# Car Rental Database Application

This is a database system developed using **Python (Tkinter)**, **SQLite**, and **XML** to manage a car rental business. It allows staff to handle customers, rentals, payments, vehicles, branches, and more, using a simple desktop interface.

## Project Context
This project was developed in **2024** as part of the **QHO541 – Advanced Database Systems** module at **Solent University**.  
Its main objective was to demonstrate database design, SQL logic, and database-driven application development.

---

## Requirements

Make sure your system has:

- Python 3.8 or above  
- Tkinter (usually comes with Python)  
- Pillow (for image upload):
  - Install it with the command:  
    `pip install pillow`  
- DB Browser for SQLite (optional, to view the `.db` file)

---

## How to Run the Application

1. Extract the zipped folder.

2. Open the extracted folder.

3. Double-click or run the Python file:
   - `main.py` (or the name of your main script)

   Or open terminal in the folder and type:
   ```
   python main.py
   ```

4. The application window will open. Use the tabs to:
   - Add or manage Customers, Rentals, Payments, Cars, etc.
   - Upload customer images
   - Export and modify rental data in XML

---

## Database Information

- File: `Rental_Car.db`
- Built with SQLite
- Tables: Customer, Rental, Payment_Table, Car, Branch, Employee, Insurance, Extras
- Images are stored in the Customer table using BLOB
- Each table contains at least 5 sample records
- Relationships use primary and foreign keys

---

## Key Features

- GUI with buttons, forms, and table views
- Input validation for empty fields
- Email encryption using SHA-256
- Image upload and saving in the database
- XML rental report export and update
- Triggers and views in the database

---

## Project Files

- `main.py` — main application
- `Rental_Car.db` — SQLite database
- `README.md` — this instruction file
- `rental_report.xml` — export generated from the app
- `rental_report_modified.xml` — updated XML version after modification

---

## Author
Witley Trombetta Seong
Created for **QHO541 - Advanced Database Systems**  
Solent University
