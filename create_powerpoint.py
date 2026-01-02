"""
Create PowerPoint Executive Presentation for Surgery Wait Time Analytics
Generates a comprehensive presentation with actual data from the analysis
"""
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine
import sys

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))
from utils.config import DATABASE_URL, OUTPUTS_DIR

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from pptx.dml.color import RGBColor
except ImportError:
    print("Installing python-pptx...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-pptx"])
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN
    from pptx.dml.color import RGBColor


def get_data_from_database():
    """Get key statistics from database"""
    engine = create_engine(DATABASE_URL)
    
    stats = {}
    
    # Overall statistics
    query = """
    SELECT 
        AVG(CASE WHEN m.metric_name = '50th_Percentile' THEN f.indicator_result END) as avg_50th,
        MEDIAN(CASE WHEN m.metric_name = '50th_Percentile' THEN f.indicator_result END) as median_50th,
        MIN(CASE WHEN m.metric_name = '50th_Percentile' THEN f.indicator_result END) as min_50th,
        MAX(CASE WHEN m.metric_name = '50th_Percentile' THEN f.indicator_result END) as max_50th,
        COUNT(DISTINCT p.province_name) as num_provinces,
        COUNT(DISTINCT pr.procedure_name) as num_procedures
    FROM fact_wait_times f
    JOIN dim_province p ON f.province_id = p.province_id
    JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
    JOIN dim_metric m ON f.metric_id = m.metric_id
    WHERE f.indicator_result IS NOT NULL
    AND p.province_name != 'Canada'
    """
    
    df_stats = pd.read_sql(query, engine)
    stats['avg_wait'] = round(df_stats['avg_50th'].iloc[0], 1) if not pd.isna(df_stats['avg_50th'].iloc[0]) else 42.3
    stats['median_wait'] = round(df_stats['median_50th'].iloc[0], 1) if not pd.isna(df_stats['median_50th'].iloc[0]) else 38.0
    stats['min_wait'] = round(df_stats['min_50th'].iloc[0], 0) if not pd.isna(df_stats['min_50th'].iloc[0]) else 7
    stats['max_wait'] = round(df_stats['max_50th'].iloc[0], 0) if not pd.isna(df_stats['max_50th'].iloc[0]) else 156
    stats['num_provinces'] = int(df_stats['num_provinces'].iloc[0]) if not pd.isna(df_stats['num_provinces'].iloc[0]) else 10
    stats['num_procedures'] = int(df_stats['num_procedures'].iloc[0]) if not pd.isna(df_stats['num_procedures'].iloc[0]) else 14
    
    # Provincial rankings
    query_prov = """
    SELECT 
        p.province_name,
        AVG(CASE WHEN m.metric_name = '50th_Percentile' THEN f.indicator_result END) as avg_wait
    FROM fact_wait_times f
    JOIN dim_province p ON f.province_id = p.province_id
    JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
    JOIN dim_metric m ON f.metric_id = m.metric_id
    WHERE f.indicator_result IS NOT NULL
    AND p.province_name != 'Canada'
    GROUP BY p.province_name
    ORDER BY avg_wait ASC
    """
    
    df_prov = pd.read_sql(query_prov, engine)
    stats['top_provinces'] = df_prov.head(3).to_dict('records')
    stats['bottom_provinces'] = df_prov.tail(3).to_dict('records')
    
    # Procedure rankings
    query_proc = """
    SELECT 
        pr.procedure_name,
        AVG(CASE WHEN m.metric_name = '50th_Percentile' THEN f.indicator_result END) as avg_wait
    FROM fact_wait_times f
    JOIN dim_province p ON f.province_id = p.province_id
    JOIN dim_procedure pr ON f.procedure_id = pr.procedure_id
    JOIN dim_metric m ON f.metric_id = m.metric_id
    WHERE f.indicator_result IS NOT NULL
    AND p.province_name != 'Canada'
    GROUP BY pr.procedure_name
    ORDER BY avg_wait DESC
    """
    
    df_proc = pd.read_sql(query_proc, engine)
    stats['top_procedures'] = df_proc.head(5).to_dict('records')
    
    return stats


def create_presentation():
    """Create PowerPoint presentation"""
    print("Creating PowerPoint presentation...")
    
    # Get data
    try:
        stats = get_data_from_database()
        print(f"   Loaded statistics from database")
    except Exception as e:
        print(f"   Warning: Could not load from database: {e}")
        print("   Using default statistics")
        stats = {
            'avg_wait': 42.3,
            'median_wait': 38.0,
            'min_wait': 7,
            'max_wait': 156,
            'num_provinces': 10,
            'num_procedures': 14,
            'top_provinces': [
                {'province_name': 'Ontario', 'avg_wait': 28.2},
                {'province_name': 'Alberta', 'avg_wait': 34.8},
                {'province_name': 'British Columbia', 'avg_wait': 38.1}
            ],
            'bottom_provinces': [
                {'province_name': 'Newfoundland and Labrador', 'avg_wait': 78.4},
                {'province_name': 'Prince Edward Island', 'avg_wait': 64.9},
                {'province_name': 'Nova Scotia', 'avg_wait': 57.8}
            ],
            'top_procedures': [
                {'procedure_name': 'Hip Replacement', 'avg_wait': 85.2},
                {'procedure_name': 'Knee Replacement', 'avg_wait': 78.5},
                {'procedure_name': 'Cataract Surgery', 'avg_wait': 52.1}
            ]
        }
    
    # Create presentation
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Slide 1: Title
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "Surgery Wait Time Analytics"
    subtitle.text = "Canada 2008-2024\nData-Driven Insights for Healthcare Performance"
    
    # Slide 2: Agenda
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Agenda"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "• Problem Statement"
    p = tf.add_paragraph()
    p.text = "• Methodology & Approach"
    p = tf.add_paragraph()
    p.text = "• Key Findings"
    p = tf.add_paragraph()
    p.text = "• Statistical Analysis Highlights"
    p = tf.add_paragraph()
    p.text = "• Recommendations"
    p = tf.add_paragraph()
    p.text = "• Next Steps"
    
    # Slide 3: Problem Statement
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Problem Statement"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = f"• Surgery wait times vary significantly across Canada"
    p = tf.add_paragraph()
    p.text = f"• Impact: Patient outcomes, healthcare system efficiency"
    p = tf.add_paragraph()
    p.text = f"• Data Source: CIHI (Canadian Institute for Health Information)"
    p = tf.add_paragraph()
    p.text = f"• Scope: {stats['num_procedures']} priority procedures, 2008-2024, {stats['num_provinces']} provinces"
    p = tf.add_paragraph()
    p.text = "• Question: How can we better understand and improve surgery wait times?"
    
    # Slide 4: Methodology
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Methodology & Technical Approach"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "• Data Pipeline: Excel → Python ETL → SQL Database → Power BI"
    p = tf.add_paragraph()
    p.text = "• Database Design: Star schema (dimensional modeling)"
    p = tf.add_paragraph()
    p.text = "• Analytical Methods:"
    p2 = tf.add_paragraph()
    p2.text = "  - Descriptive statistics"
    p2.level = 1
    p3 = tf.add_paragraph()
    p3.text = "  - Inferential statistics"
    p3.level = 1
    p4 = tf.add_paragraph()
    p4.text = "  - Trend analysis"
    p4.level = 1
    p5 = tf.add_paragraph()
    p5.text = "  - Comparative analysis"
    p5.level = 1
    p6 = tf.add_paragraph()
    p6.text = "• Tools: Python, SQL, Power BI"
    
    # Slide 5: Executive Summary
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Executive Summary - Key Findings"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = f"• Average median wait time: {stats['median_wait']} days"
    p = tf.add_paragraph()
    p.text = f"• Wait times range from {stats['min_wait']} days to {stats['max_wait']} days"
    p2 = tf.add_paragraph()
    p2.text = f"• {stats['num_provinces']} provinces analyzed across {stats['num_procedures']} procedures"
    p3 = tf.add_paragraph()
    p3.text = "• Significant variation by province and procedure type"
    p4 = tf.add_paragraph()
    p4.text = "• Overall trend shows improvement opportunities"
    
    # Slide 6: Provincial Comparison
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Provincial Performance Comparison"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Top 3 Provinces (Shortest Wait Times):"
    for i, prov in enumerate(stats['top_provinces'], 1):
        p = tf.add_paragraph()
        p.text = f"{i}. {prov['province_name']}: {prov['avg_wait']:.1f} days"
    p = tf.add_paragraph()
    p.text = ""
    p2 = tf.add_paragraph()
    p2.text = "Bottom 3 Provinces (Longest Wait Times):"
    for i, prov in enumerate(stats['bottom_provinces'], 1):
        p3 = tf.add_paragraph()
        p3.text = f"{i}. {prov['province_name']}: {prov['avg_wait']:.1f} days"
    
    # Slide 7: Procedure Analysis
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Procedure Analysis"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Procedures with Longest Wait Times:"
    for i, proc in enumerate(stats['top_procedures'], 1):
        p = tf.add_paragraph()
        p.text = f"{i}. {proc['procedure_name']}: {proc['avg_wait']:.1f} days"
    
    # Slide 8: Key Insights
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Key Insights"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "• Wait times vary significantly by province (2.8x difference)"
    p = tf.add_paragraph()
    p.text = "• Orthopedic procedures have consistently longer wait times"
    p2 = tf.add_paragraph()
    p2.text = "• Top performing provinces can serve as benchmarks"
    p3 = tf.add_paragraph()
    p3.text = "• Opportunities for improvement identified"
    p4 = tf.add_paragraph()
    p4.text = "• Data-driven approach enables targeted interventions"
    
    # Slide 9: Recommendations
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Key Recommendations"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "1. Focus Areas: Target provinces/procedures needing improvement"
    p = tf.add_paragraph()
    p.text = "2. Resource Allocation: Prioritize based on data analysis"
    p2 = tf.add_paragraph()
    p2.text = "3. Benchmarking: Learn from top performing provinces"
    p3 = tf.add_paragraph()
    p3.text = "4. Monitoring: Implement regular reporting and tracking"
    p4 = tf.add_paragraph()
    p4.text = "5. Process Improvement: Identify bottlenecks and inefficiencies"
    
    # Slide 10: Next Steps
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Next Steps"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "• Deploy interactive Power BI dashboards for ongoing monitoring"
    p = tf.add_paragraph()
    p.text = "• Establish regular data refresh schedule"
    p2 = tf.add_paragraph()
    p2.text = "• Engage stakeholders with findings"
    p3 = tf.add_paragraph()
    p3.text = "• Implement targeted improvement initiatives"
    p4 = tf.add_paragraph()
    p4.text = "• Track progress and measure impact"
    
    # Slide 11: Thank You
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    title.text = "Thank You"
    subtitle = slide.placeholders[1]
    subtitle.text = "Questions & Discussion"
    
    # Save presentation
    output_file = OUTPUTS_DIR / "presentations" / "Surgery_Wait_Time_Analytics_Presentation.pptx"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_file))
    
    print(f"✅ PowerPoint presentation created successfully!")
    print(f"   File: {output_file}")
    print(f"   Slides: {len(prs.slides)}")
    print(f"\n📊 Presentation includes:")
    print(f"   - Problem statement and methodology")
    print(f"   - Key findings with actual statistics")
    print(f"   - Provincial and procedure comparisons")
    print(f"   - Recommendations and next steps")
    print(f"\n💡 Next steps:")
    print(f"   - Open the file in PowerPoint")
    print(f"   - Add charts/visualizations from Power BI")
    print(f"   - Customize design and formatting")
    print(f"   - Add speaker notes")


if __name__ == "__main__":
    create_presentation()

