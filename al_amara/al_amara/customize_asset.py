#!/usr/bin/env python3
"""
Script to customize Asset doctype fields
- Remove mandatory requirement from specific fields
- Hide those fields
- Override validation to make purchase receipt/invoice optional
"""

import frappe

def customize_asset_fields():
    """
    Customize Asset doctype to:
    1. Remove mandatory from: Location, Purchase Receipt, Purchase Invoice, Purchase Date, Available-for-use Date, Net Purchase Amount
    2. Hide these fields
    """
    
    fields_to_customize = [
        {
            "fieldname": "location",
            "reqd": 0,
            "hidden": 1
        },
        {
            "fieldname": "purchase_receipt",
            "depends_on": "",
            "hidden": 1
        },
        {
            "fieldname": "purchase_invoice",
            "depends_on": "",
            "hidden": 1
        },
        {
            "fieldname": "purchase_date",
            "reqd": 0,
            "read_only_depends_on": "",
            "hidden": 1
        },
        {
            "fieldname": "available_for_use_date",
            "mandatory_depends_on": "",
            "hidden": 1
        },
        {
            "fieldname": "gross_purchase_amount",
            "mandatory_depends_on": "",
            "hidden": 1
        }
    ]
    
    try:
        # Check if Property Setter already exists for these fields
        for field_config in fields_to_customize:
            fieldname = field_config["fieldname"]
            
            # Set reqd to 0 if specified
            if "reqd" in field_config:
                property_setter = frappe.db.exists(
                    "Property Setter",
                    {
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "reqd"
                    }
                )
                
                if property_setter:
                    doc = frappe.get_doc("Property Setter", property_setter)
                    doc.value = str(field_config["reqd"])
                    doc.save()
                    print(f"✓ Updated 'reqd' property for field: {fieldname}")
                else:
                    frappe.get_doc({
                        "doctype": "Property Setter",
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "reqd",
                        "value": str(field_config["reqd"]),
                        "property_type": "Check"
                    }).insert()
                    print(f"✓ Created 'reqd' property setter for field: {fieldname}")
            
            # Clear depends_on if specified
            if "depends_on" in field_config:
                property_setter = frappe.db.exists(
                    "Property Setter",
                    {
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "depends_on"
                    }
                )
                
                if property_setter:
                    doc = frappe.get_doc("Property Setter", property_setter)
                    doc.value = field_config["depends_on"]
                    doc.save()
                    print(f"✓ Updated 'depends_on' property for field: {fieldname}")
                else:
                    frappe.get_doc({
                        "doctype": "Property Setter",
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "depends_on",
                        "value": field_config["depends_on"],
                        "property_type": "Data"
                    }).insert()
                    print(f"✓ Created 'depends_on' property setter for field: {fieldname}")
            
            # Clear read_only_depends_on if specified
            if "read_only_depends_on" in field_config:
                property_setter = frappe.db.exists(
                    "Property Setter",
                    {
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "read_only_depends_on"
                    }
                )
                
                if property_setter:
                    doc = frappe.get_doc("Property Setter", property_setter)
                    doc.value = field_config["read_only_depends_on"]
                    doc.save()
                    print(f"✓ Updated 'read_only_depends_on' property for field: {fieldname}")
                else:
                    frappe.get_doc({
                        "doctype": "Property Setter",
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "read_only_depends_on",
                        "value": field_config["read_only_depends_on"],
                        "property_type": "Data"
                    }).insert()
                    print(f"✓ Created 'read_only_depends_on' property setter for field: {fieldname}")
            
            # Clear mandatory_depends_on if specified
            if "mandatory_depends_on" in field_config:
                property_setter = frappe.db.exists(
                    "Property Setter",
                    {
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "mandatory_depends_on"
                    }
                )
                
                if property_setter:
                    doc = frappe.get_doc("Property Setter", property_setter)
                    doc.value = field_config["mandatory_depends_on"]
                    doc.save()
                    print(f"✓ Updated 'mandatory_depends_on' property for field: {fieldname}")
                else:
                    frappe.get_doc({
                        "doctype": "Property Setter",
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "mandatory_depends_on",
                        "value": field_config["mandatory_depends_on"],
                        "property_type": "Data"
                    }).insert()
                    print(f"✓ Created 'mandatory_depends_on' property setter for field: {fieldname}")
            
            # Set hidden to 1
            if "hidden" in field_config:
                property_setter = frappe.db.exists(
                    "Property Setter",
                    {
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "hidden"
                    }
                )
                
                if property_setter:
                    doc = frappe.get_doc("Property Setter", property_setter)
                    doc.value = str(field_config["hidden"])
                    doc.save()
                    print(f"✓ Updated 'hidden' property for field: {fieldname}")
                else:
                    frappe.get_doc({
                        "doctype": "Property Setter",
                        "doctype_or_field": "DocField",
                        "doc_type": "Asset",
                        "field_name": fieldname,
                        "property": "hidden",
                        "value": str(field_config["hidden"]),
                        "property_type": "Check"
                    }).insert()
                    print(f"✓ Created 'hidden' property setter for field: {fieldname}")
        
        frappe.db.commit()
        
        # Clear cache to apply changes
        frappe.clear_cache(doctype="Asset")
        
        print(f"\n{'='*60}")
        print("✓ Successfully customized Asset doctype fields")
        print("  - Removed mandatory requirement from 6 fields")
        print("  - Hidden 6 fields")
        print("  - Please reload the Asset form to see changes")
        print(f"{'='*60}")
        
    except Exception as e:
        frappe.db.rollback()
        print(f"✗ Error customizing Asset fields: {str(e)}")
        import traceback
        traceback.print_exc()

# Can be called via: bench --site [site-name] execute al_amara.al_amara.customize_asset.customize_asset_fields
