#!/usr/bin/env python3
"""
Healthcare Data Lifecycle - Main Application
Main entry point for the healthcare appointment management system.
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path

# Add src directory to path
sys.path.append(str(Path(__file__).parent / "src"))

from etl.data_pipeline import DataPipeline
from analytics.healthcare_analytics import HealthcareAnalytics
from visualization.dashboard import HealthcareDashboard

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('healthcare_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class HealthcareDataLifecycle:
    """
    Main class that orchestrates the complete healthcare data lifecycle.
    """
    
    def __init__(self):
        self.data_pipeline = DataPipeline()
        self.analytics = HealthcareAnalytics()
        self.dashboard = HealthcareDashboard()
        
    def run_complete_lifecycle(self):
        """
        Execute the complete data lifecycle from capture to visualization.
        """
        try:
            logger.info("Starting Healthcare Data Lifecycle Pipeline")
            
            # Stage 1: Data Capture and Ingestion
            logger.info("Stage 1: Data Capture and Ingestion")
            self.data_pipeline.extract_data()
            self.data_pipeline.transform_data()
            self.data_pipeline.load_data()
            
            # Stage 2: Data Processing and Analytics
            logger.info("Stage 2: Data Processing and Analytics")
            self.analytics.generate_kpis()
            self.analytics.analyze_trends()
            self.analytics.create_insights()
            
            # Stage 3: Data Visualization
            logger.info("Stage 3: Data Visualization")
            self.dashboard.create_dashboard()
            
            logger.info("Healthcare Data Lifecycle completed successfully!")
            
        except Exception as e:
            logger.error(f"Error in data lifecycle: {str(e)}")
            raise
    
    def run_etl_only(self):
        """Run only the ETL pipeline."""
        logger.info("Running ETL pipeline only")
        self.data_pipeline.extract_data()
        self.data_pipeline.transform_data()
        self.data_pipeline.load_data()
        logger.info("ETL pipeline completed")
    
    def run_analytics_only(self):
        """Run only the analytics pipeline."""
        logger.info("Running analytics pipeline only")
        self.analytics.generate_kpis()
        self.analytics.analyze_trends()
        self.analytics.create_insights()
        logger.info("Analytics pipeline completed")
    
    def run_dashboard_only(self):
        """Run only the dashboard."""
        logger.info("Running dashboard only")
        self.dashboard.create_dashboard()
        logger.info("Dashboard created")

def main():
    """Main function to run the healthcare data lifecycle."""
    print("🏥 Healthcare Data Lifecycle System")
    print("=" * 50)
    
    # Create necessary directories
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("data/database", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    # Initialize the system
    lifecycle = HealthcareDataLifecycle()
    
    # Check command line arguments
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        
        if mode == "etl":
            lifecycle.run_etl_only()
        elif mode == "analytics":
            lifecycle.run_analytics_only()
        elif mode == "dashboard":
            lifecycle.run_dashboard_only()
        elif mode == "full":
            lifecycle.run_complete_lifecycle()
        else:
            print(f"Unknown mode: {mode}")
            print("Available modes: etl, analytics, dashboard, full")
            return
    else:
        # Default: run complete lifecycle
        print("Running complete data lifecycle...")
        lifecycle.run_complete_lifecycle()
    
    print("\n✅ Process completed successfully!")
    print("📊 Check the dashboard at: streamlit run src/visualization/dashboard.py")

if __name__ == "__main__":
    main()
