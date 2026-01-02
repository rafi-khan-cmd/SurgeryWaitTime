"""
Main ETL Pipeline Runner
Runs the complete ETL pipeline in sequence
"""
import sys
from pathlib import Path
import subprocess

def run_script(script_path):
    """Run a Python script and handle errors"""
    print(f"\n{'='*60}")
    print(f"Running: {script_path.name}")
    print(f"{'='*60}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            check=True,
            capture_output=False,
            text=True
        )
        print(f"\n✓ {script_path.name} completed successfully\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {script_path.name} failed with error code {e.returncode}\n")
        return False
    except Exception as e:
        print(f"\n✗ Error running {script_path.name}: {str(e)}\n")
        return False

def main():
    """Run the complete ETL pipeline"""
    print("="*60)
    print("Surgery Wait Time Analytics - ETL Pipeline")
    print("="*60)
    
    # Get script directory
    script_dir = Path(__file__).parent / "src" / "etl"
    
    # Define pipeline steps in order
    pipeline_steps = [
        "01_extract_data.py",
        "02_data_cleaning.py",
        "03_data_validation.py",
        "04_statistical_analysis.py",
        "05_transform_and_load.py",
        "06_data_profiling.py"
    ]
    
    # Run each step
    for step in pipeline_steps:
        script_path = script_dir / step
        
        if not script_path.exists():
            print(f"Warning: Script not found: {script_path}")
            continue
        
        success = run_script(script_path)
        
        if not success:
            print(f"\nPipeline stopped due to error in {step}")
            print("Please fix the error and rerun the pipeline")
            sys.exit(1)
    
    print("\n" + "="*60)
    print("ETL Pipeline Completed Successfully!")
    print("="*60)
    print("\nNext steps:")
    print("1. Review outputs in data/processed/ and outputs/reports/")
    print("2. Check database at database/surgery_wait_times.db")
    print("3. Connect Power BI to the database using v_wait_times_powerbi view")
    print("4. Review documentation in docs/")
    print("\n")

if __name__ == "__main__":
    main()

