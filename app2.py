import streamlit as st
import pandas as pd
import requests
import json
import urllib3
import base64
from datetime import datetime

# 1. SSL & Connection Setup (IT Bypass)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
URL_REPORTS = "https://dncdbjhudfjultvtdlfk.supabase.co/rest/v1/monthly_reports"
URL_FLEET = "https://dncdbjhudfjultvtdlfk.supabase.co/rest/v1/factory_fleet"
KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImRuY2Riamh1ZGZqdWx0dnRkbGZrIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQ1MjYwMDcsImV4cCI6MjA5MDEwMjAwN30.cAHe9X3qpC8UJwd10bwirUrTbD2rjqmaGGzhLVnwLho"

HEADERS = {
    "apikey": KEY,
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

st.set_page_config(page_title="Factory ERP Master v5", layout="wide", page_icon="🏭")
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    .stDeployButton {display:none;}
    </style>
    """, unsafe_allow_html=True)

    
# دالة تحويل الصورة لكود (Base64) عشان تظهر في أي مكان
def encode_image(image_file):
    if image_file:
        return base64.b64encode(image_file.read()).decode()
    return None

# دالة جلب البيانات من السحاب
def fetch_cloud_data(url):
    try:
        res = requests.get(url, headers=HEADERS, verify=False)
        return res.json() if res.status_code == 200 else []
    except:
        return []

if 'logged_in' not in st.session_state: 
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🏭 Factory Operations - Cloud ERP")
    u = st.text_input("User ID")
    p = st.text_input("Password", type="password")
    if st.button("Login"):
        if p == "123": # الباسورد الموحد
            st.session_state.logged_in, st.session_state.user = True, u
            st.rerun()
        else: st.error("Wrong Password!")
else:
    is_admin = st.session_state.user in ["Ahmed", "Manager"]
    factories = ["NFM", "BMN", "GFM", "Oat", "EOCD-M", "EOCD-O", "DOM", "LEP"]
    
    st.sidebar.title(f"User: {st.session_state.user}")
    choice = st.sidebar.selectbox("Main Navigation", ["Monthly Data Entry", "Fleet Inventory", "Executive Dashboard"])
    
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # --- 1. صفحة إدخال البيانات (الـ 16 خانة كاملة) ---
    if choice == "Monthly Data Entry":
        st.header(f"📝 Reporting Entry: {st.session_state.user}")
        with st.form("master_form", clear_on_submit=True):
            f_target = st.selectbox("Factory", factories) if is_admin else st.session_state.user
            rep_date = st.date_input("Report Date")
            
            st.subheader("📊 Dispatch & KPI Section")
            c1, c2 = st.columns(2)
            d_month = c1.number_input("Total Dispatch (Ton)", min_value=0.0)
            c_month = c2.number_input("Total Containers/Trucks", min_value=0)
            
            st.divider()
            st.subheader("💰 Financials & Costs (AED)")
            c3, c4, c5, c6 = st.columns(4)
            manp = c3.number_input("Manpower Hire", min_value=0.0)
            eq_h = c4.number_input("Equip Hire", min_value=0.0)
            rep = c5.number_input("Repair Cost", min_value=0.0)
            gate = c6.number_input("Gate Pass Cost", min_value=0.0)
            
            st.divider()
            st.subheader("👷 Labor, Safety & Efficiency")
            c7, c8, c9 = st.columns(3)
            outsource = c7.number_input("Outsource Labor Count", min_value=0)
            add_eq = c8.number_input("Additional Equip Used", min_value=0)
            space_val = c9.slider("Space Utilization (%)", 0, 100, 85)
            
            safe_qty = st.number_input("Safety Incidents Qty", min_value=0)
            comp_qty = st.number_input("Complaints Qty", min_value=0)
            safe_det = st.text_area("Safety Incidents Details")
            comp_det = st.text_area("Complaints Details")

            if st.form_submit_button("Submit Data to Cloud"):
                payload = {
                    "factory_name": f_target, "report_month": rep_date.strftime("%b %Y"),
                    "total_dispatch_month": int(d_month), "total_containers_month": int(c_month),
                    "manpower_hire_charges": float(manp), "equipment_hire_charges": float(eq_h),
                    "vehicle_repair_maint": float(rep), "gate_pass_cost": float(gate),
                    "outsource_labor_count": int(outsource), "rented_equipment_count": int(add_eq),
                    "safety_incidents_count": int(safe_qty), "customer_complaints_count": int(comp_qty),
                    "space_utilization_pct": int(space_val), "safety_incidents_details": str(safe_det),
                    "customer_complaints_details": str(comp_det)
                }
                res = requests.post(URL_REPORTS, headers=HEADERS, data=json.dumps(payload), verify=False)
                if res.status_code in [200, 201]: st.success("Successfully Sent! ✅"); st.balloons()

    # --- 2. صفحة جرد المعدات (مع فلتر المصنع) ---
    elif choice == "Fleet Inventory":
        st.header("🚜 Fleet Management & Inventory")
        t1, t2 = st.tabs(["View Gallery", "Register Asset"])
        
        with t2:
            with st.form("reg_f"):
                f_owner = st.selectbox("Assign Factory", factories) if is_admin else st.session_state.user
                e_id = st.text_input("Asset ID")
                e_mod = st.text_input("Model")
                e_year = st.number_input("Year", 1990, 2026, 2018)
                img_f = st.file_uploader("Upload Image", type=['jpg','png','jpeg'])
                if st.form_submit_button("Save"):
                    img_data = encode_image(img_f)
                    p = {"factory_name": f_owner, "equipment_id": e_id, "model": e_mod, "mfg_year": int(e_year), "image_url": img_data}
                    requests.post(URL_FLEET, headers=HEADERS, data=json.dumps(p), verify=False)
                    st.success("Asset Registered! 📸")
        
        with t1:
            f_view = st.selectbox("Filter Gallery by Factory", ["All Factories"] + factories)
            res_f = fetch_cloud_data(URL_FLEET)
            if res_f:
                df_f = pd.DataFrame(res_f)
                if f_view != "All Factories": df_f = df_f[df_f['factory_name'] == f_view]
                
                cols = st.columns(3)
                for idx, row in df_f.reset_index().iterrows():
                    with cols[idx % 3]:
                        if row.get('image_url'): st.image(f"data:image/png;base64,{row['image_url']}", use_container_width=True)
                        else: st.markdown("<div style='text-align:center; font-size:60px; background:#f0f2f6; border-radius:10px;'>🚜</div>", unsafe_allow_html=True)
                        st.subheader(f"ID: {row['equipment_id']}")
                        st.write(f"**Model:** {row['model']} | **Factory:** {row['factory_name']}")
                        st.write(f"**Age:** {2026-row['mfg_year']} Yrs")
                        st.divider()

    # --- 3. الداشبورد (الفلترة المتقدمة والشارتات) ---
    elif choice == "Executive Dashboard":
        st.title("📊 Global Operations Dashboard")
        res_d = fetch_cloud_data(URL_REPORTS)
        if res_d:
            df = pd.DataFrame(res_d)
            df['Year'] = df['report_month'].apply(lambda x: x.split()[-1])
            df['Month'] = df['report_month'].apply(lambda x: x.split()[0])

            # سطر الفلاتر في الجنب
            st.sidebar.header("🔍 Global Filters")
            sel_f = st.sidebar.selectbox("Factory", ["All Factories"] + factories)
            sel_y = st.sidebar.selectbox("Year", ["All Years"] + sorted(list(df['Year'].unique()), reverse=True))
            sel_m = st.sidebar.selectbox("Month", ["All Months", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])

            # تطبيق الفلاتر
            dff = df.copy()
            if sel_f != "All Factories": dff = dff[dff['factory_name'] == sel_f]
            if sel_y != "All Years": dff = dff[dff['Year'] == sel_y]
            if sel_m != "All Months": dff = dff[dff['Month'] == sel_m]

            # عرض النتائج الرقمية
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Dispatch (Ton)", f"{dff['total_dispatch_month'].sum():,}")
            m2.metric("Total Containers", f"{dff['total_containers_month'].sum():,}")
            m3.metric("Total Costs (AED)", f"{(dff['manpower_hire_charges'].sum() + dff['vehicle_repair_maint'].sum()):,}")
            m4.metric("Avg Space %", f"{round(dff['space_utilization_pct'].mean() if not dff.empty else 0, 1)}%")

            st.divider()
            # الشارتات
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Dispatch Analysis")
                if sel_f == "All Factories":
                    st.bar_chart(dff.groupby("factory_name")["total_dispatch_month"].sum())
                else:
                    st.line_chart(dff.set_index("report_month")["total_dispatch_month"])
            
            with c2:
                st.subheader("Warehouse Capacity (Full vs Empty)")
                space_df = dff.groupby("factory_name")["space_utilization_pct"].last().reset_index()
                space_df["Empty"] = 100 - space_df["space_utilization_pct"]
                st.bar_chart(space_df.set_index("factory_name")[["space_utilization_pct", "Empty"]], color=["#FF4B4B", "#2ECC71"])

            st.subheader("📋 Filtered Summary Table")
            summary = dff.groupby("factory_name").agg({
                "total_dispatch_month": "sum", "manpower_hire_charges": "sum", "vehicle_repair_maint": "sum"
            }).reset_index()
            st.dataframe(summary, use_container_width=True)
