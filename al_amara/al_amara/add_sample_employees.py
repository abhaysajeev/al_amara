#!/usr/bin/env python3
"""
Script to add 10 sample employees to ERPNext
"""

import frappe
from frappe.utils import today, add_years

def create_sample_employees():
    """Create 10 sample employees"""
    
    # Sample employee data
    employees = [
        {
            "first_name": "Ahmed",
            "last_name": "Hassan",
            "gender": "Male",
            "date_of_birth": "1990-05-15",
            "date_of_joining": "2020-01-10",
            "company_email": "ahmed.hassan@example.com",
            "cell_number": "+966501234567",
            "status": "Active"
        },
        {
            "first_name": "Fatima",
            "last_name": "Ali",
            "gender": "Female",
            "date_of_birth": "1992-08-22",
            "date_of_joining": "2021-03-15",
            "company_email": "fatima.ali@example.com",
            "cell_number": "+966501234568",
            "status": "Active"
        },
        {
            "first_name": "Mohammed",
            "last_name": "Abdullah",
            "gender": "Male",
            "date_of_birth": "1988-12-10",
            "date_of_joining": "2019-06-01",
            "company_email": "mohammed.abdullah@example.com",
            "cell_number": "+966501234569",
            "status": "Active"
        },
        {
            "first_name": "Aisha",
            "last_name": "Salem",
            "gender": "Female",
            "date_of_birth": "1995-03-18",
            "date_of_joining": "2022-02-20",
            "company_email": "aisha.salem@example.com",
            "cell_number": "+966501234570",
            "status": "Active"
        },
        {
            "first_name": "Omar",
            "last_name": "Khalid",
            "gender": "Male",
            "date_of_birth": "1991-07-25",
            "date_of_joining": "2020-09-12",
            "company_email": "omar.khalid@example.com",
            "cell_number": "+966501234571",
            "status": "Active"
        },
        {
            "first_name": "Layla",
            "last_name": "Ibrahim",
            "gender": "Female",
            "date_of_birth": "1993-11-30",
            "date_of_joining": "2021-07-05",
            "company_email": "layla.ibrahim@example.com",
            "cell_number": "+966501234572",
            "status": "Active"
        },
        {
            "first_name": "Youssef",
            "last_name": "Mahmoud",
            "gender": "Male",
            "date_of_birth": "1989-04-08",
            "date_of_joining": "2019-11-18",
            "company_email": "youssef.mahmoud@example.com",
            "cell_number": "+966501234573",
            "status": "Active"
        },
        {
            "first_name": "Noor",
            "last_name": "Ahmad",
            "gender": "Female",
            "date_of_birth": "1994-09-14",
            "date_of_joining": "2022-05-10",
            "company_email": "noor.ahmad@example.com",
            "cell_number": "+966501234574",
            "status": "Active"
        },
        {
            "first_name": "Khalid",
            "last_name": "Rashid",
            "gender": "Male",
            "date_of_birth": "1987-01-20",
            "date_of_joining": "2018-08-25",
            "company_email": "khalid.rashid@example.com",
            "cell_number": "+966501234575",
            "status": "Active"
        },
        {
            "first_name": "Mariam",
            "last_name": "Yousef",
            "gender": "Female",
            "date_of_birth": "1996-06-05",
            "date_of_joining": "2023-01-15",
            "company_email": "mariam.yousef@example.com",
            "cell_number": "+966501234576",
            "status": "Active"
        }
    ]
    
    # Get default company
    default_company = frappe.db.get_single_value("Global Defaults", "default_company")
    if not default_company:
        companies = frappe.get_all("Company", limit=1)
        if companies:
            default_company = companies[0].name
        else:
            print("Error: No company found. Please create a company first.")
            return
    
    created_count = 0
    skipped_count = 0
    
    for emp_data in employees:
        try:
            # Check if employee with same email already exists
            existing = frappe.db.exists("Employee", {"company_email": emp_data["company_email"]})
            if existing:
                print(f"Skipping {emp_data['first_name']} {emp_data['last_name']} - already exists")
                skipped_count += 1
                continue
            
            # Create employee document
            employee = frappe.get_doc({
                "doctype": "Employee",
                "first_name": emp_data["first_name"],
                "last_name": emp_data["last_name"],
                "gender": emp_data["gender"],
                "date_of_birth": emp_data["date_of_birth"],
                "date_of_joining": emp_data["date_of_joining"],
                "company": default_company,
                "company_email": emp_data["company_email"],
                "cell_number": emp_data["cell_number"],
                "status": emp_data["status"]
            })
            
            employee.insert(ignore_permissions=True)
            frappe.db.commit()
            
            print(f"✓ Created employee: {employee.employee_name} (ID: {employee.name})")
            created_count += 1
            
        except Exception as e:
            print(f"✗ Error creating {emp_data['first_name']} {emp_data['last_name']}: {str(e)}")
            frappe.db.rollback()
    
    print(f"\n{'='*50}")
    print(f"Summary:")
    print(f"  Created: {created_count} employees")
    print(f"  Skipped: {skipped_count} employees")
    print(f"{'='*50}")

# Can be called via: bench --site [site-name] execute al_amara.al_amara.add_sample_employees.create_sample_employees
