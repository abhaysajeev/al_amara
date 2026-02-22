"""
Patches to handle junk DocType references from previous integrations
"""
import frappe
import functools


def patch_db_count():
    """Patch frappe.db.count to handle invalid DocTypes gracefully"""
    # Only patch if not already patched
    if hasattr(frappe.db.count, '_aa_patched'):
        return
    
    original_count = frappe.db.count
    
    @functools.wraps(original_count)
    def patched_count(dt, filters=None, debug=False, cache=False, distinct=True):
        # Validate DocType exists first
        if dt and not frappe.db.exists("DocType", dt):
            return 0
        
        try:
            return original_count(dt, filters, debug, cache, distinct)
        except Exception as e:
            # Catch database errors (like table doesn't exist) and return 0
            error_msg = str(e)
            error_type = str(type(e))
            if ("doesn't exist" in error_msg or 
                "Table" in error_msg or 
                "ProgrammingError" in error_type or
                "1146" in error_msg):  # MySQL error code for table doesn't exist
                return 0
            # Re-raise if it's a different error
            raise
    
    patched_count._aa_patched = True
    frappe.db.count = patched_count


def apply_patches():
    """Apply all patches - called on app startup and after migrate"""
    try:
        patch_db_count()
    except Exception:
        # If patching fails, continue anyway
        pass
