"""
04_statistical_analysis.py
Generate statistical summaries, distributions, correlations
"""
import pandas as pd
import numpy as np
import sys
from pathlib import Path
from scipy import stats
from scipy.stats import shapiro, normaltest, pearsonr, spearmanr

sys.path.append(str(Path(__file__).parent.parent))
from utils.config import PROCESSED_DATA_DIR, VISUALIZATIONS_DIR, REPORTS_DIR
from utils.helpers import setup_logging, save_dataframe, load_dataframe, get_timestamp
import matplotlib.pyplot as plt
import seaborn as sns

logger = setup_logging()

# Set plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

def calculate_descriptive_statistics(df):
    """Calculate comprehensive descriptive statistics"""
    logger.info("Calculating descriptive statistics...")
    
    if 'Indicator_result' not in df.columns:
        logger.warning("Indicator_result column not found")
        return pd.DataFrame()
    
    # Filter to numeric values only
    numeric_data = df[df['Indicator_result'].notna()]['Indicator_result']
    
    if len(numeric_data) == 0:
        logger.warning("No numeric data for statistical analysis")
        return pd.DataFrame()
    
    stats_dict = {
        'Count': len(numeric_data),
        'Mean': numeric_data.mean(),
        'Median': numeric_data.median(),
        'Mode': numeric_data.mode().iloc[0] if len(numeric_data.mode()) > 0 else np.nan,
        'Std_Dev': numeric_data.std(),
        'Variance': numeric_data.var(),
        'Min': numeric_data.min(),
        'Max': numeric_data.max(),
        'Range': numeric_data.max() - numeric_data.min(),
        'Q1': numeric_data.quantile(0.25),
        'Q3': numeric_data.quantile(0.75),
        'IQR': numeric_data.quantile(0.75) - numeric_data.quantile(0.25),
        'Skewness': numeric_data.skew(),
        'Kurtosis': numeric_data.kurtosis(),
        'Percentile_10': numeric_data.quantile(0.10),
        'Percentile_25': numeric_data.quantile(0.25),
        'Percentile_50': numeric_data.quantile(0.50),
        'Percentile_75': numeric_data.quantile(0.75),
        'Percentile_90': numeric_data.quantile(0.90),
        'Percentile_95': numeric_data.quantile(0.95),
        'Percentile_99': numeric_data.quantile(0.99)
    }
    
    stats_df = pd.DataFrame([stats_dict])
    logger.info("Descriptive statistics calculated")
    
    return stats_df

def test_normality(df):
    """Perform normality tests"""
    logger.info("Performing normality tests...")
    
    if 'Indicator_result' not in df.columns:
        return pd.DataFrame()
    
    numeric_data = df[df['Indicator_result'].notna()]['Indicator_result']
    
    if len(numeric_data) < 3:
        logger.warning("Insufficient data for normality tests")
        return pd.DataFrame()
    
    # Sample if too large (Shapiro-Wilk has limits)
    sample_size = min(5000, len(numeric_data))
    sample_data = numeric_data.sample(n=sample_size, random_state=42) if len(numeric_data) > sample_size else numeric_data
    
    results = {}
    
    # Shapiro-Wilk test (good for small to medium samples)
    try:
        if len(sample_data) >= 3 and len(sample_data) <= 5000:
            stat, p_value = shapiro(sample_data)
            results['Shapiro_Wilk_Statistic'] = stat
            results['Shapiro_Wilk_PValue'] = p_value
            results['Shapiro_Wilk_Normal'] = p_value > 0.05
    except Exception as e:
        logger.warning(f"Shapiro-Wilk test failed: {e}")
    
    # D'Agostino's normality test (works for larger samples)
    try:
        if len(sample_data) >= 8:
            stat, p_value = normaltest(sample_data)
            results['D_Agostino_Statistic'] = stat
            results['D_Agostino_PValue'] = p_value
            results['D_Agostino_Normal'] = p_value > 0.05
    except Exception as e:
        logger.warning(f"D'Agostino test failed: {e}")
    
    results_df = pd.DataFrame([results])
    logger.info("Normality tests completed")
    
    return results_df

def calculate_correlations(df):
    """Calculate correlations between variables"""
    logger.info("Calculating correlations...")
    
    # For correlation analysis, we need to pivot the data
    # Create a wide format with wait times by province and year
    
    correlations = []
    
    # Correlation between 50th and 90th percentiles
    if 'Metric' in df.columns and 'Indicator_result' in df.columns:
        pivot_data = df[df['Metric'].isin(['50th_Percentile', '90th_Percentile'])].pivot_table(
            index=['Province', 'Indicator', 'Data_year'],
            columns='Metric',
            values='Indicator_result'
        ).reset_index()
        
        if '50th_Percentile' in pivot_data.columns and '90th_Percentile' in pivot_data.columns:
            corr_data = pivot_data[['50th_Percentile', '90th_Percentile']].dropna()
            
            if len(corr_data) > 2:
                pearson_corr, pearson_p = pearsonr(corr_data['50th_Percentile'], corr_data['90th_Percentile'])
                spearman_corr, spearman_p = spearmanr(corr_data['50th_Percentile'], corr_data['90th_Percentile'])
                
                correlations.append({
                    'Variable1': '50th_Percentile',
                    'Variable2': '90th_Percentile',
                    'Pearson_Correlation': pearson_corr,
                    'Pearson_PValue': pearson_p,
                    'Spearman_Correlation': spearman_corr,
                    'Spearman_PValue': spearman_p,
                    'Sample_Size': len(corr_data)
                })
    
    if correlations:
        corr_df = pd.DataFrame(correlations)
        logger.info("Correlations calculated")
        return corr_df
    else:
        logger.info("No correlation data available")
        return pd.DataFrame()

def analyze_by_group(df, group_by_col, value_col='Indicator_result'):
    """Calculate statistics grouped by a column"""
    logger.info(f"Analyzing by {group_by_col}...")
    
    if group_by_col not in df.columns or value_col not in df.columns:
        logger.warning(f"Columns {group_by_col} or {value_col} not found")
        return pd.DataFrame()
    
    grouped_stats = df.groupby(group_by_col)[value_col].agg([
        'count', 'mean', 'median', 'std', 'min', 'max',
        lambda x: x.quantile(0.25),
        lambda x: x.quantile(0.75)
    ]).reset_index()
    
    grouped_stats.columns = [group_by_col, 'Count', 'Mean', 'Median', 'Std_Dev', 'Min', 'Max', 'Q1', 'Q3']
    grouped_stats['IQR'] = grouped_stats['Q3'] - grouped_stats['Q1']
    
    logger.info(f"Group analysis by {group_by_col} completed")
    return grouped_stats

def create_statistical_summary(df):
    """Create comprehensive statistical summary"""
    logger.info("Creating statistical summary...")
    
    summary_results = {}
    
    # Overall descriptive statistics
    desc_stats = calculate_descriptive_statistics(df)
    if not desc_stats.empty:
        summary_results['Descriptive_Statistics'] = desc_stats
    
    # Normality tests
    normality_tests = test_normality(df)
    if not normality_tests.empty:
        summary_results['Normality_Tests'] = normality_tests
    
    # Correlations
    correlations = calculate_correlations(df)
    if not correlations.empty:
        summary_results['Correlations'] = correlations
    
    # Statistics by province
    province_stats = analyze_by_group(df, 'Province')
    if not province_stats.empty:
        summary_results['Province_Statistics'] = province_stats
    
    # Statistics by procedure (Indicator)
    if 'Indicator' in df.columns:
        procedure_stats = analyze_by_group(df, 'Indicator')
        if not procedure_stats.empty:
            summary_results['Procedure_Statistics'] = procedure_stats
    
    # Statistics by year
    if 'Data_year' in df.columns:
        year_stats = analyze_by_group(df, 'Data_year')
        if not year_stats.empty:
            summary_results['Year_Statistics'] = year_stats
    
    logger.info("Statistical summary created")
    return summary_results

def create_distribution_plots(df, output_dir):
    """Create distribution visualization plots"""
    logger.info("Creating distribution plots...")
    
    if 'Indicator_result' not in df.columns:
        logger.warning("Indicator_result column not found for plotting")
        return
    
    numeric_data = df[df['Indicator_result'].notna()]['Indicator_result']
    
    if len(numeric_data) == 0:
        logger.warning("No numeric data for plotting")
        return
    
    # Create figure with multiple subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Histogram
    axes[0, 0].hist(numeric_data, bins=50, edgecolor='black', alpha=0.7)
    axes[0, 0].set_title('Distribution of Indicator Results (Histogram)')
    axes[0, 0].set_xlabel('Indicator Result')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Box plot
    axes[0, 1].boxplot(numeric_data, vert=True)
    axes[0, 1].set_title('Distribution of Indicator Results (Box Plot)')
    axes[0, 1].set_ylabel('Indicator Result')
    axes[0, 1].grid(True, alpha=0.3)
    
    # Q-Q plot (for normality check)
    stats.probplot(numeric_data, dist="norm", plot=axes[1, 0])
    axes[1, 0].set_title('Q-Q Plot (Normality Check)')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Density plot
    axes[1, 1].hist(numeric_data, bins=50, density=True, alpha=0.7, label='Data')
    # Overlay normal distribution
    mu, sigma = numeric_data.mean(), numeric_data.std()
    x = np.linspace(numeric_data.min(), numeric_data.max(), 100)
    axes[1, 1].plot(x, stats.norm.pdf(x, mu, sigma), 'r-', label='Normal Distribution')
    axes[1, 1].set_title('Density Plot with Normal Overlay')
    axes[1, 1].set_xlabel('Indicator Result')
    axes[1, 1].set_ylabel('Density')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    output_file = output_dir / "04_distribution_analysis.png"
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.close()
    
    logger.info(f"Distribution plots saved to {output_file}")

if __name__ == "__main__":
    logger.info("=" * 50)
    logger.info("Starting Statistical Analysis")
    logger.info("=" * 50)
    
    try:
        # Load cleaned data
        input_file = PROCESSED_DATA_DIR / "02_cleaned_data.csv"
        if not input_file.exists():
            logger.error(f"Input file not found: {input_file}")
            logger.info("Please run 02_data_cleaning.py first")
            sys.exit(1)
        
        df_clean = load_dataframe(input_file, file_format='csv')
        logger.info(f"Loaded {len(df_clean)} rows for statistical analysis")
        
        # Create statistical summary
        summary_results = create_statistical_summary(df_clean)
        
        # Save each component of the summary
        for name, result_df in summary_results.items():
            if not result_df.empty:
                output_file = REPORTS_DIR / f"04_statistical_{name.lower()}.csv"
                save_dataframe(result_df, output_file, file_format='csv')
                logger.info(f"Saved {name} to {output_file}")
        
        # Create visualization plots
        create_distribution_plots(df_clean, VISUALIZATIONS_DIR)
        
        logger.info("=" * 50)
        logger.info("Statistical Analysis Completed Successfully")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"Statistical analysis failed: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)

