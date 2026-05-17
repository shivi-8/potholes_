import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import os
import random
import numpy as np
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json

# ════════════════════════════════════════════════════════════════
# PAGE CONFIG & STYLING
# ════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="🛣️ AI Driven Road Infrastructure Monitoring",
    page_icon="🛣️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional Dark Theme with AI aesthetic
st.markdown("""
<style>
    * {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1a2e 100%);
        color: #e0e0e0;
    }
    
    html {
        background: linear-gradient(135deg, #0a0e27 0%, #1a1a2e 100%);
    }
    
    /* Titles & Headers */
    h1 {
        color: #00d4ff;
        text-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
        font-weight: 800;
        letter-spacing: 1px;
    }
    
    h2 {
        color: #00d4ff;
        border-bottom: 2px solid #e94560;
        padding-bottom: 10px;
    }
    
    h3 {
        color: #ffffff;
        font-weight: 700;
    }
    
    /* Metrics */
    .stMetric {
        background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 4px solid #e94560;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    
    .stMetric:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 24px rgba(233, 69, 96, 0.3);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(22, 33, 62, 0.8);
        border-radius: 12px;
        padding: 10px;
        border-bottom: 2px solid #e94560;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #94a3b8;
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        color: #00d4ff;
        background: rgba(0, 212, 255, 0.1);
        border-bottom: 3px solid #e94560;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #e94560 0%, #d32f2f 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(233, 69, 96, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(233, 69, 96, 0.5);
    }
    
    /* Cards */
    .card {
        background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        border-left: 4px solid #e94560;
        transition: all 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 24px rgba(233, 69, 96, 0.3);
    }
    
    /* Severity Colors */
    .critical {
        border-left-color: #d32f2f;
    }
    
    .severe {
        border-left-color: #ff9800;
    }
    
    .moderate {
        border-left-color: #06d6a0;
    }
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# DATA LOADING
# ════════════════════════════════════════════════════════════════

@st.cache_data
def load_severe_potholes():
    """Load critical severe potholes data"""
    df = pd.read_csv("severe_potholes_metadata.csv")
    df = df.dropna(subset=['lat', 'lon', 'image'])
    return df

@st.cache_data
def load_all_data():
    """Load complete infrastructure monitoring data"""
    df = pd.read_csv("complete_final_dataset_metadata.csv")
    meta_df = pd.read_csv("metadata.csv")
    df = df.merge(meta_df[['image', 'objects']], on='image', how='left')
    df['objects'] = df['objects'].fillna(0).astype(int)
    df = df.dropna(subset=['lat', 'lon', 'image'])
    
    def categorize_severity(count):
        if count >= 3:
            return "Critical"
        elif count >= 1:
            return "Severe"
        else:
            return "Moderate"
    
    df['severity'] = df['objects'].apply(categorize_severity)
    return df

severe_df = load_severe_potholes()
all_df = load_all_data()
image_dir = "images"
severe_image_dir = "severe_potholes"

# ════════════════════════════════════════════════════════════════
# COLOR UTILITIES
# ════════════════════════════════════════════════════════════════

SEVERITY_COLORS = {
    "Critical": {"hex": "red", "rgb": "#d32f2f", "icon": "🔴"},
    "Severe": {"hex": "orange", "rgb": "#ff9800", "icon": "🟠"},
    "Moderate": {"hex": "green", "rgb": "#06d6a0", "icon": "🟢"}
}

def get_icon_color(severity):
    return SEVERITY_COLORS.get(severity, {}).get("hex", "blue")

def get_rgb_color(severity):
    return SEVERITY_COLORS.get(severity, {}).get("rgb", "#3b82f6")

def get_severity_icon(severity):
    return SEVERITY_COLORS.get(severity, {}).get("icon", "⚪")

# ════════════════════════════════════════════════════════════════
# HEADER - AI DRIVEN MONITORING
# ════════════════════════════════════════════════════════════════

st.markdown("""
<div style="text-align: center; padding: 30px 0; margin-bottom: 20px;">
    <h1 style="font-size: 3em; margin: 0;">🛣️ AI DRIVEN ROAD INFRASTRUCTURE</h1>
    <h1 style="font-size: 2.5em; margin: 0; color: #e94560;">MONITORING SYSTEM</h1>
    <p style="color: #00d4ff; font-size: 1.1em; margin-top: 10px;">Real-time Pothole Detection & Automated Maintenance Coordination</p>
    <p style="color: #06d6a0; font-size: 0.95em;">🤖 AI-Powered Analysis | 📍 Precision Geolocation | 🚀 Predictive Maintenance</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ════════════════════════════════════════════════════════════════
# CRITICAL ALERTS
# ════════════════════════════════════════════════════════════════

st.markdown("### 🚨 CRITICAL ALERTS - SEVERE POTHOLES DETECTED")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "🔴 Critical Issues",
        len(severe_df),
        f"Immediate Action Required"
    )

with col2:
    st.metric(
        "⏱️ Avg. Days Pending",
        f"{severe_df['days_identified'].mean():.1f}",
        f"Max: {severe_df['days_identified'].max()} days"
    )

with col3:
    st.metric(
        "📍 Areas Affected",
        len(severe_df['zone'].unique()),
        "Different zones"
    )

with col4:
    st.metric(
        "🔧 Maintenance Needed",
        f"{len(severe_df)}",
        "Action items"
    )

st.divider()

# ════════════════════════════════════════════════════════════════
# MAIN TABS
# ════════════════════════════════════════════════════════════════

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🗺️ Critical Hotspots", "📊 Analytics", "🖼️ Evidence", "📋 Queue", "🌐 Full Network"])

# TAB 1: SEVERE POTHOLES MAP
with tab1:
    st.markdown("### 🔥 CRITICAL HOTSPOTS MAP - Severe Potholes (Delhi/Noida)")
    st.markdown("*Click on the colored pins to view detailed information*")
    
    col_map_left, col_map_right = st.columns([4, 1])
    
    with col_map_right:
        st.markdown("**Filters**")
        severity_filter = st.multiselect(
            "Severity Filter",
            ["Critical", "Severe"],
            default=["Critical", "Severe"],
            key="severity_filter_severe"
        )
        
        zone_filter = st.multiselect(
            "Select Zones",
            severe_df['zone'].unique(),
            default=severe_df['zone'].unique()[:5],
            key="zone_filter"
        )
    
    with col_map_left:
        filtered_severe = severe_df[
            (severe_df["severity"].isin(severity_filter)) & 
            (severe_df["zone"].isin(zone_filter))
        ]
        
        map_center = [filtered_severe["lat"].mean(), filtered_severe["lon"].mean()]
        m = folium.Map(
            location=map_center,
            zoom_start=12,
            tiles="CartoDB positron",
            prefer_canvas=True
        )
        
        for idx, row in filtered_severe.iterrows():
            if pd.isna(row['lat']) or pd.isna(row['lon']):
                continue
            
            popup_html = f"""
            <div style="font-family: Arial; width: 300px; background: #1a1a2e; padding: 15px; border-radius: 10px; border-left: 4px solid {get_rgb_color(row['severity'])};">
                <h4 style="color: #00d4ff; margin: 0 0 10px 0;"><b>⚠️ {row['severity'].upper()} POTHOLE</b></h4>
                <hr style="margin: 8px 0; border-color: #333;">
                <p style="color: #e0e0e0; margin: 5px 0;"><b>📍 Street:</b> {row['street_name']}</p>
                <p style="color: #e0e0e0; margin: 5px 0;"><b>🏢 Zone:</b> {row['zone']}</p>
                <p style="color: #e0e0e0; margin: 5px 0;"><b>📸 Image:</b> {row['image']}</p>
                <p style="color: {get_rgb_color(row['severity'])}; margin: 5px 0;"><b>Severity:</b> {row['severity']}</p>
                <p style="color: #e0e0e0; margin: 5px 0;"><b>📅 Days:</b> {row['days_identified']} days</p>
                <p style="color: #e0e0e0; margin: 5px 0;"><b>🔧 Maintenance:</b> {row['maintenance_address']}</p>
                <p style="color: #06d6a0; margin: 5px 0;"><b>📐 Coords:</b> {row['lat']:.4f}, {row['lon']:.4f}</p>
            </div>
            """
            
            icon_color = get_icon_color(row['severity'])
            
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=12 if row["severity"] == "Critical" else 10,
                color=icon_color,
                fill=True,
                fillColor=icon_color,
                fillOpacity=0.9,
                weight=3,
                popup=folium.Popup(popup_html, max_width=350),
                tooltip=f"{row['severity']} - {row['street_name']}"
            ).add_to(m)
        
        from folium.plugins import HeatMap
        heat_data = [
            [row['lat'], row['lon'], (3 if row['severity'] == 'Critical' else 2)]
            for _, row in filtered_severe.iterrows()
            if not (pd.isna(row['lat']) or pd.isna(row['lon']))
        ]
        
        if heat_data:
            HeatMap(heat_data, radius=25, blur=30, max_zoom=1).add_to(m)
        
        st_folium(m, width=1200, height=700)
        
        st.caption(f"📍 Showing {len(filtered_severe)} critical locations")

# TAB 2: ANALYTICS
with tab2:
    st.markdown("### 📊 INFRASTRUCTURE MONITORING ANALYTICS")
    
    col_analytics1, col_analytics2 = st.columns(2)
    
    with col_analytics1:
        st.markdown("**Severity Distribution**")
        severity_dist = pd.DataFrame({
            'Severity': ['Critical', 'Severe'],
            'Count': [
                len(severe_df[severe_df['severity'] == 'Critical']),
                len(severe_df[severe_df['severity'] == 'Severe'])
            ]
        })
        
        fig_severity = px.pie(
            severity_dist,
            values='Count',
            names='Severity',
            color='Severity',
            color_discrete_map={
                'Critical': '#d32f2f',
                'Severe': '#ff9800'
            },
            hole=0.4
        )
        fig_severity.update_layout(
            height=400,
            template="plotly_dark",
            font=dict(size=12, color='#e0e0e0'),
            paper_bgcolor='rgba(22, 33, 62, 0.5)',
            plot_bgcolor='rgba(22, 33, 62, 0.5)'
        )
        st.plotly_chart(fig_severity, use_container_width='stretch')
    
    with col_analytics2:
        st.markdown("**Days Pending Distribution**")
        fig_days = px.box(
            y=severe_df['days_identified'],
            labels={'y': 'Days Pending'},
            color_discrete_sequence=['#00d4ff']
        )
        fig_days.update_layout(
            height=400,
            template="plotly_dark",
            font=dict(size=12, color='#e0e0e0'),
            showlegend=False,
            paper_bgcolor='rgba(22, 33, 62, 0.5)',
            plot_bgcolor='rgba(22, 33, 62, 0.5)'
        )
        st.plotly_chart(fig_days, use_container_width='stretch')

# TAB 3: EVIDENCE GALLERY
with tab3:
    st.markdown("### 📸 SEVERE POTHOLE EVIDENCE GALLERY")
    
    col_gallery_filter = st.columns([2, 1, 1])
    
    with col_gallery_filter[0]:
        gallery_severity = st.multiselect(
            "Filter by Severity",
            ["Critical", "Severe"],
            default=["Critical", "Severe"],
            key="gallery_severity"
        )
    
    with col_gallery_filter[1]:
        num_images = st.number_input("Number of Images", 6, 30, 12)
    
    with col_gallery_filter[2]:
        sort_by = st.selectbox("Sort By", ["Days (Oldest)", "Days (Newest)"])
    
    gallery_df = severe_df[severe_df['severity'].isin(gallery_severity)].copy()
    
    if "Oldest" in sort_by:
        gallery_df = gallery_df.sort_values('days_identified', ascending=False)
    else:
        gallery_df = gallery_df.sort_values('days_identified', ascending=True)
    
    gallery_df = gallery_df.head(num_images)
    
    cols = st.columns(4)
    for idx, (_, row) in enumerate(gallery_df.iterrows()):
        img_path = os.path.join(severe_image_dir, row["image"])
        
        with cols[idx % 4]:
            st.markdown(f'<div class="card {row["severity"].lower()}">', unsafe_allow_html=True)
            
            if os.path.exists(img_path):
                try:
                    img = Image.open(img_path)
                    st.image(img, use_column_width='always')
                    
                    severity_icon = get_severity_icon(row['severity'])
                    st.markdown(f"""
                    <div style="padding: 12px; background: rgba(0, 0, 0, 0.5); border-radius: 8px; margin-top: 10px;">
                        <p style="margin: 5px 0; color: #00d4ff;"><b>📍 {row['street_name']}</b></p>
                        <p style="margin: 5px 0; color: {get_rgb_color(row['severity'])}; font-weight: bold;">{severity_icon} {row['severity']}</p>
                        <p style="margin: 5px 0; color: #e0e0e0; font-size: 0.9em;">📅 {row['days_identified']} days</p>
                        <p style="margin: 5px 0; color: #06d6a0; font-size: 0.85em;">🔧 {row['maintenance_address'][:20]}...</p>
                    </div>
                    """, unsafe_allow_html=True)
                except:
                    st.warning(f"Could not load {row['image']}")
            
            st.markdown('</div>', unsafe_allow_html=True)

# TAB 4: MAINTENANCE QUEUE
with tab4:
    st.markdown("### 🔧 MAINTENANCE PRIORITY QUEUE")
    
    display_df = severe_df.copy().sort_values('days_identified', ascending=False)
    display_df = display_df[['street_name', 'severity', 'days_identified', 'zone', 'maintenance_address']].copy()
    display_df.columns = ['Street Location', 'Severity', 'Days Pending', 'Zone', 'Maintenance Address']
    
    st.dataframe(
        display_df,
        use_container_width='stretch',
        height=600
    )
    
    csv = severe_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Queue (CSV)",
        data=csv,
        file_name="pothole_queue.csv",
        mime="text/csv"
    )

# TAB 5: FULL NETWORK COVERAGE
with tab5:
    st.markdown("### 🌐 COMPLETE NETWORK COVERAGE MAP")
    
    col_full_map_left, col_full_map_right = st.columns([4, 1])
    
    with col_full_map_right:
        st.markdown("**Coverage Filters**")
        severity_coverage = st.multiselect(
            "Severity Levels",
            ["Critical", "Severe", "Moderate"],
            default=["Critical", "Severe", "Moderate"],
            key="coverage_severity"
        )
    
    with col_full_map_left:
        filtered_all = all_df[all_df["severity"].isin(severity_coverage)]
        
        map_center = [filtered_all["lat"].mean(), filtered_all["lon"].mean()]
        m_full = folium.Map(
            location=map_center,
            zoom_start=11,
            tiles="CartoDB positron"
        )
        
        for _, row in filtered_all.iterrows():
            if pd.isna(row['lat']) or pd.isna(row['lon']):
                continue
            
            radius = 10 if row['severity'] == 'Critical' else (7 if row['severity'] == 'Severe' else 4)
            
            folium.CircleMarker(
                location=[row["lat"], row["lon"]],
                radius=radius,
                color=get_icon_color(row["severity"]),
                fill=True,
                fillColor=get_icon_color(row["severity"]),
                fillOpacity=0.7,
                weight=2,
                popup=f"{row['severity']} - {row['image']}"
            ).add_to(m_full)
        
        from folium.plugins import HeatMap
        heat_data_full = [
            [row['lat'], row['lon'], (3 if row['severity'] == 'Critical' else (2 if row['severity'] == 'Severe' else 1))]
            for _, row in filtered_all.iterrows()
            if not (pd.isna(row['lat']) or pd.isna(row['lon']))
        ]
        
        if heat_data_full:
            HeatMap(heat_data_full, radius=30, blur=35, max_zoom=1).add_to(m_full)
        
        st_folium(m_full, width=1200, height=700)
        
        st.caption(f"📍 Showing {len(filtered_all)} locations out of {len(all_df)} detections")

st.divider()
st.markdown("""
<div style="text-align: center; padding: 20px; color: #00d4ff;">
    <p>🤖 AI Driven Road Infrastructure Monitoring | 📡 Real-time Detection | 🚀 Predictive Maintenance</p>
    <p style="color: #06d6a0; font-size: 0.9em;">Powered by Advanced Computer Vision & Geospatial Analytics</p>
</div>
""", unsafe_allow_html=True)
