"""
Interactive Streamlit Dashboard for Surgery Wait Time Analytics
Run with: streamlit run dashboard.py
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sqlalchemy import create_engine
import sys
from pathlib import Path

# Add src to path for imports
sys.path.append(str(Path(__file__).parent / "src"))
from utils.config import DATABASE_URL

# Page configuration
st.set_page_config(
    page_title="Surgery Wait Time Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load data from database"""
    try:
        engine = create_engine(DATABASE_URL)
        query = """
            SELECT * FROM v_wait_times_powerbi
            WHERE indicator_result IS NOT NULL
        """
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        return pd.DataFrame()

def main():
    # Header
    st.markdown('<p class="main-header">🏥 Surgery Wait Time Analytics</p>', unsafe_allow_html=True)
    st.markdown("### Canada 2008-2024 | Priority Procedures Analysis")
    
    # Load data
    df = load_data()
    
    if df.empty:
        st.warning("⚠️ No data found. Please run the ETL pipeline first: `python run_etl_pipeline.py`")
        return
    
    # Sidebar filters
    st.sidebar.header("📊 Filters")
    
    # Province filter
    provinces = ['All'] + sorted(df['province_name'].dropna().unique().tolist())
    selected_province = st.sidebar.selectbox("Province", provinces)
    
    # Procedure filter
    procedures = ['All'] + sorted(df['procedure_name'].dropna().unique().tolist())
    selected_procedure = st.sidebar.selectbox("Procedure", procedures)
    
    # Year filter
    years = sorted(df['data_year'].dropna().unique().tolist())
    year_range = st.sidebar.slider("Year Range", int(min(years)), int(max(years)), (int(min(years)), int(max(years))))
    
    # Metric filter
    metrics = df['metric_name'].dropna().unique().tolist()
    selected_metric = st.sidebar.multiselect("Metrics", metrics, default=['50th_Percentile', '90th_Percentile'])
    
    # Apply filters
    filtered_df = df.copy()
    if selected_province != 'All':
        filtered_df = filtered_df[filtered_df['province_name'] == selected_province]
    if selected_procedure != 'All':
        filtered_df = filtered_df[filtered_df['procedure_name'] == selected_procedure]
    if year_range:
        filtered_df = filtered_df[
            (filtered_df['data_year'] >= year_range[0]) & 
            (filtered_df['data_year'] <= year_range[1])
        ]
    if selected_metric:
        filtered_df = filtered_df[filtered_df['metric_name'].isin(selected_metric)]
    
    # KPI Metrics
    st.markdown("---")
    st.markdown("## 📈 Key Performance Indicators")
    
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    
    with kpi_col1:
        median_wait = filtered_df[filtered_df['metric_name'] == '50th_Percentile']['indicator_result'].median()
        st.metric("Median Wait Time", f"{median_wait:.1f} days" if pd.notna(median_wait) else "N/A")
    
    with kpi_col2:
        p90_wait = filtered_df[filtered_df['metric_name'] == '90th_Percentile']['indicator_result'].median()
        st.metric("90th Percentile", f"{p90_wait:.1f} days" if pd.notna(p90_wait) else "N/A")
    
    with kpi_col3:
        total_procedures = filtered_df['procedure_name'].nunique()
        st.metric("Procedures", total_procedures)
    
    with kpi_col4:
        total_provinces = filtered_df['province_name'].nunique()
        st.metric("Provinces", total_provinces)
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", 
        "🗺️ Provincial Analysis", 
        "🏥 Procedure Analysis", 
        "📈 Trends", 
        "📋 Data Explorer"
    ])
    
    with tab1:
        st.markdown("### Overview Dashboard")
        
        # Wait time distribution
        wait_time_data = filtered_df[filtered_df['metric_name'] == '50th_Percentile']
        if not wait_time_data.empty:
            fig_hist = px.histogram(
                wait_time_data, 
                x='indicator_result',
                nbins=50,
                title='Distribution of Wait Times (50th Percentile)',
                labels={'indicator_result': 'Wait Time (days)', 'count': 'Frequency'}
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        
        # Top procedures by wait time
        col1, col2 = st.columns(2)
        
        with col1:
            procedure_avg = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby('procedure_name')['indicator_result'].mean().sort_values(ascending=True).head(10)
            if not procedure_avg.empty:
                fig_bar = px.bar(
                    x=procedure_avg.values,
                    y=procedure_avg.index,
                    orientation='h',
                    title='Top 10 Procedures by Average Wait Time',
                    labels={'x': 'Average Wait Time (days)', 'y': 'Procedure'}
                )
                fig_bar.update_layout(yaxis={'categoryorder': 'total ascending'})
                st.plotly_chart(fig_bar, use_container_width=True)
        
        with col2:
            province_avg = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby('province_name')['indicator_result'].mean().sort_values(ascending=True)
            if not province_avg.empty:
                fig_bar2 = px.bar(
                    x=province_avg.values,
                    y=province_avg.index,
                    orientation='h',
                    title='Provinces by Average Wait Time',
                    labels={'x': 'Average Wait Time (days)', 'y': 'Province'}
                )
                fig_bar2.update_layout(yaxis={'categoryorder': 'total ascending'})
                st.plotly_chart(fig_bar2, use_container_width=True)
    
    with tab2:
        st.markdown("### Provincial Comparison")
        
        # Provincial comparison chart
        province_data = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby(['province_name', 'data_year'])['indicator_result'].mean().reset_index()
        
        if not province_data.empty:
            fig_prov = px.line(
                province_data,
                x='data_year',
                y='indicator_result',
                color='province_name',
                title='Wait Time Trends by Province',
                labels={'indicator_result': 'Wait Time (days)', 'data_year': 'Year'}
            )
            st.plotly_chart(fig_prov, use_container_width=True)
        
        # Provincial comparison table
        province_summary = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby('province_name')['indicator_result'].agg(['mean', 'median', 'std', 'count']).round(2)
        province_summary.columns = ['Mean', 'Median', 'Std Dev', 'Count']
        province_summary = province_summary.sort_values('Mean')
        
        st.markdown("#### Provincial Statistics")
        st.dataframe(province_summary, use_container_width=True)
    
    with tab3:
        st.markdown("### Procedure Analysis")
        
        # Procedure comparison
        procedure_data = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby(['procedure_name', 'data_year'])['indicator_result'].mean().reset_index()
        
        if not procedure_data.empty:
            fig_proc = px.line(
                procedure_data,
                x='data_year',
                y='indicator_result',
                color='procedure_name',
                title='Wait Time Trends by Procedure',
                labels={'indicator_result': 'Wait Time (days)', 'data_year': 'Year'}
            )
            st.plotly_chart(fig_proc, use_container_width=True)
        
        # Procedure summary
        procedure_summary = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby('procedure_name')['indicator_result'].agg(['mean', 'median', 'std', 'count']).round(2)
        procedure_summary.columns = ['Mean', 'Median', 'Std Dev', 'Count']
        procedure_summary = procedure_summary.sort_values('Mean', ascending=False)
        
        st.markdown("#### Procedure Statistics")
        st.dataframe(procedure_summary, use_container_width=True)
    
    with tab4:
        st.markdown("### Trend Analysis")
        
        # Time series
        trend_data = filtered_df[filtered_df['metric_name'] == '50th_Percentile'].groupby('data_year')['indicator_result'].mean().reset_index()
        
        if not trend_data.empty:
            fig_trend = px.line(
                trend_data,
                x='data_year',
                y='indicator_result',
                title='Overall Wait Time Trend (2008-2024)',
                labels={'indicator_result': 'Average Wait Time (days)', 'data_year': 'Year'},
                markers=True
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        
        # Year-over-year change
        if len(trend_data) > 1:
            trend_data['yoy_change'] = trend_data['indicator_result'].diff()
            trend_data['yoy_pct_change'] = (trend_data['indicator_result'].pct_change() * 100).round(2)
            
            fig_yoy = px.bar(
                trend_data.iloc[1:],  # Skip first year (no YoY data)
                x='data_year',
                y='yoy_pct_change',
                title='Year-over-Year % Change',
                labels={'yoy_pct_change': 'YoY % Change', 'data_year': 'Year'},
                color='yoy_pct_change',
                color_continuous_scale='RdYlGn_r'
            )
            st.plotly_chart(fig_yoy, use_container_width=True)
    
    with tab5:
        st.markdown("### Data Explorer")
        
        # Display filtered data
        st.markdown(f"#### Showing {len(filtered_df)} records")
        
        # Column selector
        columns_to_show = st.multiselect(
            "Select columns to display",
            filtered_df.columns.tolist(),
            default=['province_name', 'procedure_name', 'data_year', 'metric_name', 'indicator_result']
        )
        
        if columns_to_show:
            display_df = filtered_df[columns_to_show]
            st.dataframe(display_df, use_container_width=True, height=400)
            
            # Download button
            csv = display_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Data as CSV",
                data=csv,
                file_name="surgery_wait_times.csv",
                mime="text/csv"
            )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        <p>Surgery Wait Time Analytics | Data Source: CIHI | Built with Streamlit</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

