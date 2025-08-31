#!/usr/bin/env python3
"""
Healthcare Data Lifecycle Demo
Demonstrates the complete data pipeline from capture to visualization.
"""

import os
import sys
from pathlib import Path

def main():
    """Run the healthcare data lifecycle demo."""
    print("🏥 Healthcare Data Lifecycle Demo")
    print("=" * 50)
    
    # Check if appointments.csv exists
    if not Path("appointments.csv").exists():
        print("❌ Error: appointments.csv not found!")
        print("Please ensure the appointments.csv file is in the current directory.")
        return
    
    print("✅ Found appointments.csv")
    print("📊 Starting data lifecycle pipeline...")
    
    # Create necessary directories
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("data/database", exist_ok=True)
    
    print("📁 Created data directories")
    
    # Run the ETL pipeline
    print("\n🔄 Running ETL Pipeline...")
    try:
        from src.etl.data_pipeline import DataPipeline
        
        pipeline = DataPipeline()
        pipeline.extract_data()
        pipeline.transform_data()
        pipeline.load_data()
        
        print("✅ ETL Pipeline completed successfully!")
        
    except Exception as e:
        print(f"❌ Error in ETL pipeline: {str(e)}")
        return
    
    # Run analytics
    print("\n📈 Running Analytics...")
    try:
        from src.analytics.healthcare_analytics import HealthcareAnalytics
        
        analytics = HealthcareAnalytics()
        analytics.generate_kpis()
        analytics.analyze_trends()
        analytics.create_insights()
        
        # Generate reports
        report = analytics.generate_reports()
        
        print("✅ Analytics completed successfully!")
        print(f"📋 Generated {len(report.get('insights', []))} business insights")
        
    except Exception as e:
        print(f"❌ Error in analytics: {str(e)}")
        return
    
    # Display summary
    print("\n📊 Data Lifecycle Summary:")
    print(f"   • Data Source: {Path('appointments.csv').stat().st_size} bytes")
    print(f"   • Database: {Path('data/database/healthcare.db').stat().st_size} bytes")
    print(f"   • Analytics Report: {Path('data/processed/analytics_report.json').stat().st_size} bytes")
    
    print("\n🎯 Next Steps:")
    print("   1. View the interactive dashboard:")
    print("      streamlit run src/visualization/dashboard.py")
    print("   2. Explore data in Jupyter notebook:")
    print("      jupyter notebook notebooks/data_exploration.ipynb")
    print("   3. Check generated reports in data/processed/")
    
    print("\n✅ Demo completed successfully!")

if __name__ == "__main__":
    main()
