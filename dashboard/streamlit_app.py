from __future__ import annotations

import os
from datetime import datetime
import pandas as pd
import requests
import streamlit as st

# Server config
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000/api/v1")
STATIC_BASE_URL = API_BASE_URL.replace("/api/v1", "/static")

# Custom Styles for Premium Dark Theme
THEME_CSS = """
<style>
    /* Main Background & Fonts */
    .stApp {
        background-color: #0d0e15;
        color: #e2e8f0;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 600;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
        background-color: #161925;
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        border-radius: 8px;
        padding: 8px 16px;
        transition: all 0.3s;
        font-weight: 500;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff;
        background-color: rgba(255, 255, 255, 0.03);
    }
    .stTabs [aria-selected="true"] {
        background-color: #6366f1 !important;
        color: #ffffff !important;
    }
    
    /* Metrics and Cards */
    .card-container {
        background: #161925;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }
    
    .metric-value {
        font-size: 32px;
        font-weight: 700;
        color: #6366f1;
        margin: 5px 0;
    }
    .metric-label {
        font-size: 14px;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Smart Locker visualization */
    .locker-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
        gap: 15px;
        margin: 20px 0;
    }
    .locker-box {
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        font-weight: 600;
        transition: all 0.3s;
        border: 2px solid;
    }
    .locker-available {
        background-color: rgba(16, 185, 129, 0.1);
        border-color: #10b981;
        color: #10b981;
    }
    .locker-locked {
        background-color: rgba(239, 68, 68, 0.1);
        border-color: #ef4444;
        color: #ef4444;
    }
    .locker-open-active {
        background-color: rgba(99, 102, 241, 0.2);
        border-color: #6366f1;
        color: #ffffff;
        animation: pulse 1.5s infinite;
        box-shadow: 0 0 15px #6366f1;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
</style>
"""

# API Helpers
def api_get(path: str) -> list[dict] | dict:
    try:
        response = requests.get(f"{API_BASE_URL}{path}", timeout=15)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        st.error(f"Error fetching data from backend: {exc}")
        return []

def api_post(path: str, payload: dict) -> dict:
    response = requests.post(f"{API_BASE_URL}{path}", json=payload, timeout=15)
    response.raise_for_status()
    return response.json()

def api_put(path: str, payload: dict) -> dict:
    response = requests.put(f"{API_BASE_URL}{path}", json=payload, timeout=15)
    response.raise_for_status()
    return response.json()

def api_upload_face(employee_id: str, file_bytes: bytes, filename: str) -> dict:
    files = {"file": (filename, file_bytes, "image/jpeg")}
    response = requests.post(f"{API_BASE_URL}/employees/{employee_id}/face", files=files, timeout=30)
    response.raise_for_status()
    return response.json()

def api_capture_face_local(employee_id: str) -> dict:
    response = requests.post(f"{API_BASE_URL}/employees/{employee_id}/capture-face", timeout=30)
    response.raise_for_status()
    return response.json()

def api_identify_face(file_bytes: bytes) -> dict:
    files = {"file": ("identify.jpg", file_bytes, "image/jpeg")}
    response = requests.post(f"{API_BASE_URL}/vending/identify", files=files, timeout=30)
    response.raise_for_status()
    return response.json()

def api_identify_face_local() -> dict:
    response = requests.post(f"{API_BASE_URL}/vending/identify-local", timeout=30)
    response.raise_for_status()
    return response.json()

def load_dataframe(path: str) -> pd.DataFrame:
    data = api_get(path)
    if not data:
        return pd.DataFrame()
    if isinstance(data, dict):
        return pd.DataFrame([data])
    return pd.DataFrame(data)

# Init Page config
st.set_page_config(page_title="VisionAsset Management", layout="wide")
st.markdown(THEME_CSS, unsafe_gradient=True, unsafe_allow_html=True)

# App Title & Header
st.title("🛡️ VisionAsset Kiosk & Admin")
st.caption("AI-powered asset vending machine controller & inventory management system")

# Session State Initialization
if "auth_employee" not in st.session_state:
    st.session_state.auth_employee = None
if "checkout_success" not in st.session_state:
    st.session_state.checkout_success = None
if "active_opened_locker" not in st.session_state:
    st.session_state.active_opened_locker = None

# Top Metrics Row
metrics_cols = st.columns(4)

try:
    df_employees = load_dataframe("/employees")
    df_assets = load_dataframe("/assets")
    df_inventory = load_dataframe("/inventory")
    df_transactions = load_dataframe("/transactions")
except Exception as e:
    st.error(f"Cannot connect to the server: {e}")
    st.stop()

with metrics_cols[0]:
    st.markdown(f"""
    <div class="card-container">
        <div class="metric-label">Registered Employees</div>
        <div class="metric-value">{len(df_employees) if not df_employees.empty else 0}</div>
    </div>
    """, unsafe_allow_html=True)

with metrics_cols[1]:
    st.markdown(f"""
    <div class="card-container">
        <div class="metric-label">Managed Assets</div>
        <div class="metric-value">{len(df_assets) if not df_assets.empty else 0}</div>
    </div>
    """, unsafe_allow_html=True)

with metrics_cols[2]:
    st.markdown(f"""
    <div class="card-container">
        <div class="metric-label">In-Stock Record</div>
        <div class="metric-value">{len(df_inventory) if not df_inventory.empty else 0}</div>
    </div>
    """, unsafe_allow_html=True)

with metrics_cols[3]:
    st.markdown(f"""
    <div class="card-container">
        <div class="metric-label">Total Transactions</div>
        <div class="metric-value">{len(df_transactions) if not df_transactions.empty else 0}</div>
    </div>
    """, unsafe_allow_html=True)


# Tabs definition
tab_kiosk, tab_employees, tab_assets, tab_lockers, tab_transactions = st.tabs([
    "🤖 Kiosk Mode (Face Vending)", 
    "👥 Employee Directory & Face Registry", 
    "📦 Assets & Inventory", 
    "🔒 Smart Locker Control", 
    "📜 History & Logs"
])

# -----------------
# TAB 1: KIOSK MODE
# -----------------
with tab_kiosk:
    st.header("🤖 Vending Machine Smart Kiosk")
    st.write("Secure employee identification via Face Recognition, asset selection, and smart locker control.")
    
    kiosk_left, kiosk_right = st.columns([1, 1])
    
    with kiosk_left:
        st.subheader("Step 1: Authenticate Face")
        
        # Show authentication options
        auth_mode = st.radio("Face Input Method", ["Browser Webcam (Upload)", "Server Webcam (OpenCV)"])
        
        if auth_mode == "Browser Webcam (Upload)":
            camera_image = st.camera_input("Smile for the camera")
            if camera_image:
                if st.button("Authenticate Captured Face", type="primary"):
                    with st.spinner("Recognizing face..."):
                        try:
                            employee = api_identify_face(camera_image.getvalue())
                            st.session_state.auth_employee = employee
                            st.success(f"Verified! Welcome, {employee['full_name']}!")
                            st.balloons()
                        except Exception as exc:
                            st.error(f"Authentication failed: {exc}")
                            
        else:
            st.info("Make sure a webcam is connected directly to the server machine.")
            if st.button("Trigger Server Webcam & Authenticate", type="primary"):
                with st.spinner("Capturing & identifying via server camera..."):
                    try:
                        employee = api_identify_face_local()
                        st.session_state.auth_employee = employee
                        st.success(f"Verified! Welcome, {employee['full_name']}!")
                        st.balloons()
                    except Exception as exc:
                        st.error(f"Authentication failed: {exc}")

        # Cancel / Logout button
        if st.session_state.auth_employee:
            st.write(f"Logged in as: **{st.session_state.auth_employee['full_name']}** ({st.session_state.auth_employee['employee_code']})")
            if st.button("Reset / Exit Kiosk"):
                st.session_state.auth_employee = None
                st.session_state.checkout_success = None
                st.session_state.active_opened_locker = None
                st.rerun()

    with kiosk_right:
        if st.session_state.auth_employee:
            emp = st.session_state.auth_employee
            st.subheader(f"Step 2: Select & Issue Assets")
            st.write(f"Department: {emp.get('department') or 'General'}")
            
            # Asset list selection
            if not df_assets.empty:
                # Merge inventory with assets for availability
                df_inv_full = load_dataframe("/inventory")
                
                asset_list = []
                for row in df_assets.itertuples(index=False):
                    avail = 0
                    if not df_inv_full.empty and "asset_id" in df_inv_full.columns:
                        match = df_inv_full[df_inv_full["asset_id"] == str(row.id)]
                        if not match.empty:
                            avail = int(match.iloc[0]["quantity_available"])
                    
                    asset_list.append({
                        "id": str(row.id),
                        "sku": row.sku,
                        "name": row.name,
                        "category": row.category,
                        "available": avail
                    })
                
                # Show assets selection form
                with st.form("kiosk_checkout_form"):
                    selected_asset_idx = st.selectbox(
                        "Choose Asset", 
                        range(len(asset_list)), 
                        format_func=lambda idx: f"{asset_list[idx]['sku']} - {asset_list[idx]['name']} ({asset_list[idx]['available']} available)"
                    )
                    qty = st.number_input("Select Quantity", min_value=1, max_value=max(1, asset_list[selected_asset_idx]['available']), value=1, step=1)
                    checkout_submitted = st.form_submit_button("Request Checkout")
                    
                if checkout_submitted:
                    chosen = asset_list[selected_asset_idx]
                    if chosen['available'] < qty:
                        st.error("Requested quantity exceeds available stock.")
                    else:
                        payload = {
                            "employee_id": emp["id"],
                            "assets": [{"asset_id": chosen["id"], "quantity": qty}]
                        }
                        try:
                            with st.spinner("Processing checkout..."):
                                txn = api_post("/vending/checkout", payload)
                                st.session_state.checkout_success = txn
                                
                                # Retrieve locker compartment detail
                                if txn.get("locker_id"):
                                    locker_detail = api_get(f"/lockers/{txn['locker_id']}")
                                    st.session_state.active_opened_locker = locker_detail
                                st.success("Assets approved for release!")
                        except Exception as exc:
                            st.error(f"Checkout failed: {exc}")
            else:
                st.info("No assets registered in the catalog yet.")
                
            # Render visual locker release status
            if st.session_state.checkout_success:
                st.markdown("---")
                st.subheader("Step 3: Collect Assets from Compartment")
                
                txn = st.session_state.checkout_success
                locker = st.session_state.active_opened_locker
                
                if locker:
                    st.warning(f"🔓 Locker compartment **{locker['compartment_number']}** is unlocked!")
                    st.info("Please retrieve your assets from the blinking compartment and close the door.")
                    
                    # Renders a locker visualization grid
                    lockers_list = api_get("/lockers")
                    if lockers_list:
                        grid_html = '<div class="locker-grid">'
                        for loc in lockers_list:
                            status_class = "locker-available" if loc["is_available"] else "locker-locked"
                            door_status = "🔒 Locked"
                            
                            # If it is the unlocked compartment for this transaction
                            if str(loc["id"]) == str(locker["id"]):
                                status_class = "locker-open-active"
                                door_status = "🔓 OPENED"
                                
                            grid_html += f"""
                            <div class="locker-box {status_class}">
                                <div style="font-size: 24px;">🚪</div>
                                <div>{loc['compartment_number']}</div>
                                <div style="font-size: 11px; margin-top: 5px;">{door_status}</div>
                            </div>
                            """
                        grid_html += "</div>"
                        st.markdown(grid_html, unsafe_allow_html=True)
                else:
                    st.success("Checkout completed (no locker assignment required).")
        else:
            st.info("🔐 Please authenticate your identity using the scanner to access the vending menu.")


# -----------------
# TAB 2: EMPLOYEES
# -----------------
with tab_employees:
    st.header("👥 Employees & Face Enrollment")
    
    emp_left, emp_right = st.columns([2, 1])
    
    with emp_left:
        st.subheader("Employee Directory")
        if not df_employees.empty:
            # Map face status
            df_display = df_employees.copy()
            df_display["face_registered"] = df_display["face_embedding_path"].apply(
                lambda p: "✅ Registered" if p and os.path.exists(str(p)) else "⚠️ Missing"
            )
            display_cols = ["employee_code", "full_name", "email", "department", "face_registered", "is_active"]
            st.dataframe(df_display[display_cols], use_container_width=True)
        else:
            st.info("No employees registered yet.")
            
        # Add Employee Form
        st.markdown("---")
        st.subheader("Register New Employee")
        with st.form("add_employee_form"):
            code = st.text_input("Employee Code (Unique ID)", placeholder="EMP101")
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            dept = st.text_input("Department")
            submitted = st.form_submit_button("Add Employee")
            
        if submitted:
            if not code or not name:
                st.error("Employee code and full name are required.")
            else:
                payload = {
                    "employee_code": code,
                    "full_name": name,
                    "email": email if email else None,
                    "department": dept if dept else None,
                    "is_active": True
                }
                try:
                    new_emp = api_post("/employees", payload)
                    st.success(f"Employee {new_emp['full_name']} registered successfully!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Error creating employee: {exc}")

    with emp_right:
        st.subheader("Face Enrollment Portal")
        if not df_employees.empty:
            employee_map = {
                f"{row.employee_code} - {row.full_name}": str(row.id)
                for row in df_employees.itertuples(index=False)
            }
            selected_emp_name = st.selectbox("Select Employee for Face Registry", list(employee_map.keys()))
            selected_emp_id = employee_map[selected_emp_name]
            
            # Fetch full employee details to see current image if registered
            emp_detail = api_get(f"/employees/{selected_emp_id}")
            
            if emp_detail.get("face_embedding_path"):
                st.success("Face image enrolled for this employee!")
                # Show image
                try:
                    img_path = emp_detail["face_embedding_path"]
                    # Render absolute path from FastAPI static
                    filename = os.path.basename(img_path)
                    st.image(f"{STATIC_BASE_URL}/faces/{filename}", caption=emp_detail["full_name"], width=200)
                except Exception as e:
                    st.error(f"Failed to display enrolled photo: {e}")
            else:
                st.warning("No face registered for this employee yet.")
                
            st.write("---")
            st.write("**Enroll Face Image:**")
            
            enroll_method = st.radio("Enrollment Input Source", ["Browser Camera Live", "Server Kiosk Camera (OpenCV)", "File Upload"])
            
            if enroll_method == "Browser Camera Live":
                camera_file = st.camera_input("Capture Employee Face Profile", key="enroll_camera")
                if camera_file:
                    if st.button("Upload & Enroll Photo", key="btn_enroll_browser"):
                        with st.spinner("Registering face..."):
                            try:
                                api_upload_face(selected_emp_id, camera_file.getvalue(), f"{selected_emp_id}.jpg")
                                st.success("Face enrolled successfully!")
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Registry failed: {exc}")
                                
            elif enroll_method == "Server Kiosk Camera (OpenCV)":
                if st.button("Capture via Server Camera", key="btn_enroll_server"):
                    with st.spinner("Triggering server webcam..."):
                        try:
                            api_capture_face_local(selected_emp_id)
                            st.success("Face enrolled successfully via kiosk webcam!")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Kiosk webcam failed: {exc}")
                            
            else:
                uploaded_file = st.file_uploader("Upload Image File", type=["jpg", "jpeg", "png"])
                if uploaded_file:
                    if st.button("Process & Enroll File", key="btn_enroll_file"):
                        with st.spinner("Saving face image..."):
                            try:
                                api_upload_face(selected_emp_id, uploaded_file.getvalue(), uploaded_file.name)
                                st.success("Face enrolled successfully!")
                                st.rerun()
                            except Exception as exc:
                                st.error(f"Upload failed: {exc}")
        else:
            st.info("Register an employee first to enroll their face image.")


# -----------------
# TAB 3: ASSETS
# -----------------
with tab_assets:
    st.header("📦 Assets & Inventory Catalog")
    
    asset_left, asset_right = st.columns([2, 1])
    
    with asset_left:
        st.subheader("Asset Catalog & Stock Status")
        if not df_assets.empty:
            # Join with inventory records
            df_inv_list = load_dataframe("/inventory")
            df_full_catalog = df_assets.copy()
            
            if not df_inv_list.empty and "asset_id" in df_inv_list.columns:
                df_full_catalog = df_full_catalog.merge(
                    df_inv_list[["asset_id", "quantity_total", "quantity_available", "quantity_reserved", "reorder_level"]], 
                    left_on="id", 
                    right_on="asset_id", 
                    how="left"
                )
                df_full_catalog.drop(columns=["asset_id"], errors="ignore", inplace=True)
            else:
                df_full_catalog["quantity_total"] = 0
                df_full_catalog["quantity_available"] = 0
                df_full_catalog["quantity_reserved"] = 0
                df_full_catalog["reorder_level"] = 0
                
            display_cols = ["sku", "name", "category", "model_number", "quantity_total", "quantity_available", "quantity_reserved", "reorder_level", "checkout_limit_days"]
            st.dataframe(df_full_catalog[display_cols].fillna(0), use_container_width=True)
        else:
            st.info("Catalog is empty.")
            
        # Add Asset Form
        st.markdown("---")
        st.subheader("Add New Asset")
        with st.form("add_asset_form"):
            sku = st.text_input("Asset SKU (Barcode/ID)", placeholder="HEADSET-001")
            name = st.text_input("Asset Name", placeholder="Jabra Evolve 75")
            cat = st.text_input("Category", placeholder="Audio Accessories")
            desc = st.text_area("Description")
            model = st.text_input("Model Number", placeholder="HSC040W")
            limit = st.number_input("Checkout Limit (Days)", min_value=1, value=1)
            submitted_asset = st.form_submit_button("Add Asset")
            
        if submitted_asset:
            if not sku or not name or not cat:
                st.error("SKU, Name, and Category are required.")
            else:
                payload = {
                    "sku": sku,
                    "name": name,
                    "category": cat,
                    "description": desc if desc else None,
                    "model_number": model if model else None,
                    "checkout_limit_days": int(limit),
                    "is_active": True
                }
                try:
                    new_ast = api_post("/assets", payload)
                    st.success(f"Asset '{new_ast['name']}' created!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Failed to create asset: {exc}")

    with asset_right:
        st.subheader("Manage Inventory & Restock")
        if not df_assets.empty:
            asset_map = {
                f"{row.sku} - {row.name}": str(row.id)
                for row in df_assets.itertuples(index=False)
            }
            selected_asset_name = st.selectbox("Select Asset to Restock", list(asset_map.keys()))
            selected_asset_id = asset_map[selected_asset_name]
            
            # Fetch existing inventory for this asset
            inv_record = api_get(f"/inventory/asset/{selected_asset_id}")
            
            if isinstance(inv_record, dict) and "id" in inv_record:
                st.info(f"Current Stock: {inv_record['quantity_total']} total | {inv_record['quantity_available']} available | {inv_record['quantity_reserved']} reserved")
                with st.form("update_inventory_form"):
                    total_qty = st.number_input("Adjust Total Stock", min_value=0, value=int(inv_record['quantity_total']))
                    reorder_lvl = st.number_input("Reorder Level Alert", min_value=0, value=int(inv_record['reorder_level']))
                    inv_submitted = st.form_submit_button("Update Stock Levels")
                    
                if inv_submitted:
                    # Available quantity is generally total - reserved
                    avail_qty = total_qty - int(inv_record['quantity_reserved'])
                    if avail_qty < 0:
                        st.error("Invalid adjustment: Total stock cannot be smaller than reserved stock.")
                    else:
                        payload = {
                            "quantity_total": int(total_qty),
                            "quantity_available": int(avail_qty),
                            "reorder_level": int(reorder_lvl)
                        }
                        try:
                            api_put(f"/inventory/{inv_record['id']}", payload)
                            st.success("Stock levels updated!")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Stock update failed: {exc}")
            else:
                st.warning("No inventory record initialized for this asset.")
                with st.form("init_inventory_form"):
                    total_qty = st.number_input("Initial Total Stock", min_value=0, value=10)
                    reorder_lvl = st.number_input("Reorder Level Alert", min_value=0, value=2)
                    inv_init_submitted = st.form_submit_button("Initialize Inventory")
                    
                if inv_init_submitted:
                    payload = {
                        "asset_id": selected_asset_id,
                        "quantity_total": int(total_qty),
                        "quantity_available": int(total_qty),
                        "quantity_reserved": 0,
                        "reorder_level": int(reorder_lvl)
                    }
                    try:
                        api_post("/inventory", payload)
                        st.success("Inventory record created successfully!")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Failed to initialize inventory: {exc}")
        else:
            st.info("Register assets to initialize inventory counts.")


# -----------------
# TAB 4: LOCKERS
# -----------------
with tab_lockers:
    st.header("🔒 Smart Locker Control Center")
    
    lock_left, lock_right = st.columns([2, 1])
    
    with lock_left:
        st.subheader("Physical Smart Locker Units")
        lockers_list = api_get("/lockers")
        
        if lockers_list:
            df_lockers = pd.DataFrame(lockers_list)
            # Reorder columns
            display_cols = ["locker_code", "compartment_number", "is_available", "is_locked", "assigned_transaction_id"]
            st.dataframe(df_lockers[display_cols], use_container_width=True)
            
            # Interactive Grid Control
            st.write("---")
            st.subheader("Manual Override & Locker Control Commands")
            
            override_cols = st.columns(3)
            for idx, locker in enumerate(lockers_list):
                col_idx = idx % 3
                with override_cols[col_idx]:
                    st.markdown(f"""
                    <div style="border:1px solid rgba(255,255,255,0.08); border-radius:8px; padding:15px; margin-bottom:10px; background-color:#161925;">
                        <strong>Compartment: {locker['compartment_number']}</strong><br/>
                        Code: {locker['locker_code']}<br/>
                        Status: {'🔒 Locked' if locker['is_locked'] else '🔓 Unlocked'}<br/>
                        Avail: {'✅ Yes' if locker['is_available'] else '❌ In Use'}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    cmd_cols = st.columns(2)
                    with cmd_cols[0]:
                        if locker['is_locked']:
                            if st.button("🔓 Unlock", key=f"unlock_{locker['id']}"):
                                api_put(f"/lockers/{locker['id']}", {"is_locked": False})
                                st.success("Unlocked!")
                                st.rerun()
                        else:
                            if st.button("🔒 Lock", key=f"lock_{locker['id']}"):
                                api_put(f"/lockers/{locker['id']}", {"is_locked": True})
                                st.success("Locked!")
                                st.rerun()
                    with cmd_cols[1]:
                        if locker['is_available']:
                            if st.button("Disable", key=f"dis_{locker['id']}"):
                                api_put(f"/lockers/{locker['id']}", {"is_available": False})
                                st.success("Disabled!")
                                st.rerun()
                        else:
                            if st.button("Enable", key=f"en_{locker['id']}"):
                                api_put(f"/lockers/{locker['id']}", {"is_available": True, "assigned_transaction_id": None})
                                st.success("Enabled!")
                                st.rerun()
        else:
            st.info("No locker compartments registered.")

    with lock_right:
        st.subheader("Add Locker Compartment")
        with st.form("add_locker_form"):
            locker_code = st.text_input("Locker Group Code", placeholder="LOCKER-G1")
            comp_num = st.text_input("Compartment Number / label", placeholder="COMP-A1")
            submitted_locker = st.form_submit_button("Install Locker Compartment")
            
        if submitted_locker:
            if not locker_code or not comp_num:
                st.error("Locker group code and compartment label are required.")
            else:
                payload = {
                    "locker_code": locker_code,
                    "compartment_number": comp_num,
                    "is_available": True,
                    "is_locked": True
                }
                try:
                    new_lock = api_post("/lockers", payload)
                    st.success(f"Locker compartment {new_lock['compartment_number']} successfully integrated!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Error registering locker: {exc}")


# -----------------
# TAB 5: LOGS & HISTORY
# -----------------
with tab_transactions:
    st.header("📜 System Audit Trail & History")
    
    logs_tabs = st.tabs(["🛒 Transaction Logs", "🛡️ Audit Log Timeline"])
    
    with logs_tabs[0]:
        st.subheader("Vending Transactions")
        if not df_transactions.empty:
            # Map employee name
            df_txn_disp = df_transactions.copy()
            
            if not df_employees.empty and "employee_id" in df_txn_disp.columns:
                df_txn_disp = df_txn_disp.merge(
                    df_employees[["id", "employee_code", "full_name"]], 
                    left_on="employee_id", 
                    right_on="id", 
                    how="left"
                )
                df_txn_disp.drop(columns=["id_y", "id"], errors="ignore", inplace=True)
                df_txn_disp["employee"] = df_txn_disp["employee_code"] + " - " + df_txn_disp["full_name"]
            
            display_cols = ["transaction_number", "employee", "status", "requested_quantity", "fulfilled_quantity", "created_at", "fulfilled_at"]
            # Filter standard columns present
            actual_display = [col for col in display_cols if col in df_txn_disp.columns]
            st.dataframe(df_txn_disp[actual_display].sort_values(by="created_at", ascending=False), use_container_width=True)
        else:
            st.info("No vending transactions recorded.")
            
    with logs_tabs[1]:
        st.subheader("System Security & Audit Events")
        
        # Load all audit logs
        audit_logs_list = api_get("/audit-logs")
        
        if audit_logs_list:
            df_audit = pd.DataFrame(audit_logs_list)
            
            if not df_employees.empty and "employee_id" in df_audit.columns:
                # Merge employee codes
                df_audit = df_audit.merge(
                    df_employees[["id", "employee_code"]],
                    left_on="employee_id",
                    right_on="id",
                    how="left"
                )
                df_audit.drop(columns=["id_y", "id"], errors="ignore", inplace=True)
                df_audit.rename(columns={"employee_code": "actor_employee_code"}, inplace=True)
                
            display_cols = ["actor_employee_code", "action", "entity_type", "entity_id", "message", "created_at"]
            actual_display = [col for col in display_cols if col in df_audit.columns]
            
            # Highlight failed authentication attempts in red
            st.dataframe(df_audit[actual_display].sort_values(by="created_at", ascending=False), use_container_width=True)
        else:
            st.info("No security or audit events recorded.")
