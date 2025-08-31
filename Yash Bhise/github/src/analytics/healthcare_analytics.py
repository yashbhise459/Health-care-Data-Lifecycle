"""
Healthcare Analytics Module
Performs data analysis and generates insights for the healthcare system.
"""

import pandas as pd
import numpy as np
import sqlite3
import logging
from pathlib import Path
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class HealthcareAnalytics:
    """
    Analytics engine for healthcare data analysis.
    """
    
    def __init__(self):
        self.database_path = Path("data/database/healthcare.db")
        self.connection = None
        self.analytics_results = {}
        
    def generate_kpis(self):
        """Generate key performance indicators."""
        logger.info("Generating KPIs...")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Load data
            appointments_df = pd.read_sql("SELECT * FROM appointments", self.connection)
            doctors_df = pd.read_sql("SELECT * FROM doctors", self.connection)
            departments_df = pd.read_sql("SELECT * FROM departments", self.connection)
            
            # Calculate KPIs
            kpis = {
                'total_appointments': len(appointments_df),
                'confirmed_appointments': len(appointments_df[appointments_df['status'] == 'Confirmed']),
                'pending_appointments': len(appointments_df[appointments_df['status'] == 'Pending']),
                'total_doctors': len(doctors_df),
                'total_departments': len(departments_df),
                'avg_wait_time': appointments_df['wait_time_minutes'].mean(),
                'avg_satisfaction': appointments_df['satisfaction_score'].mean(),
                'total_revenue': appointments_df['cost'].sum(),
                'appointment_confirmation_rate': (len(appointments_df[appointments_df['status'] == 'Confirmed']) / len(appointments_df)) * 100
            }
            
            self.analytics_results['kpis'] = kpis
            logger.info("KPIs generated successfully")
            
        except Exception as e:
            logger.error(f"Error generating KPIs: {str(e)}")
            raise
        finally:
            if self.connection:
                self.connection.close()
    
    def analyze_trends(self):
        """Analyze appointment and performance trends."""
        logger.info("Analyzing trends...")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Load appointments data
            appointments_df = pd.read_sql("SELECT * FROM appointments", self.connection)
            appointments_df['appointment_date'] = pd.to_datetime(appointments_df['appointment_date'])
            
            # Daily appointment trends
            daily_trends = appointments_df.groupby('appointment_date').agg({
                'appointment_id': 'count',
                'cost': 'sum',
                'wait_time_minutes': 'mean',
                'satisfaction_score': 'mean'
            }).reset_index()
            
            daily_trends.columns = ['date', 'appointment_count', 'daily_revenue', 'avg_wait_time', 'avg_satisfaction']
            
            # Weekly trends
            appointments_df['week'] = appointments_df['appointment_date'].dt.isocalendar().week
            weekly_trends = appointments_df.groupby('week').agg({
                'appointment_id': 'count',
                'cost': 'sum',
                'wait_time_minutes': 'mean'
            }).reset_index()
            
            # Monthly trends
            appointments_df['month'] = appointments_df['appointment_date'].dt.month
            monthly_trends = appointments_df.groupby('month').agg({
                'appointment_id': 'count',
                'cost': 'sum',
                'satisfaction_score': 'mean'
            }).reset_index()
            
            # Department performance trends
            dept_trends = appointments_df.groupby('department').agg({
                'appointment_id': 'count',
                'cost': 'sum',
                'wait_time_minutes': 'mean',
                'satisfaction_score': 'mean'
            }).reset_index()
            
            # Doctor performance trends
            doctor_trends = appointments_df.groupby('doctor_name').agg({
                'appointment_id': 'count',
                'cost': 'sum',
                'satisfaction_score': 'mean'
            }).reset_index()
            
            trends = {
                'daily_trends': daily_trends.to_dict('records'),
                'weekly_trends': weekly_trends.to_dict('records'),
                'monthly_trends': monthly_trends.to_dict('records'),
                'department_trends': dept_trends.to_dict('records'),
                'doctor_trends': doctor_trends.to_dict('records')
            }
            
            self.analytics_results['trends'] = trends
            logger.info("Trend analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Error analyzing trends: {str(e)}")
            raise
        finally:
            if self.connection:
                self.connection.close()
    
    def create_insights(self):
        """Generate business insights and recommendations."""
        logger.info("Creating business insights...")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Load data
            appointments_df = pd.read_sql("SELECT * FROM appointments", self.connection)
            doctors_df = pd.read_sql("SELECT * FROM doctors", self.connection)
            departments_df = pd.read_sql("SELECT * FROM departments", self.connection)
            
            insights = []
            
            # Appointment type analysis
            appointment_type_analysis = appointments_df.groupby('appointment_type').agg({
                'appointment_id': 'count',
                'cost': 'sum',
                'satisfaction_score': 'mean'
            }).reset_index()
            
            most_popular_type = appointment_type_analysis.loc[appointment_type_analysis['appointment_id'].idxmax()]
            insights.append({
                'category': 'Appointment Types',
                'insight': f"Most popular appointment type is '{most_popular_type['appointment_type']}' with {most_popular_type['appointment_id']} appointments",
                'recommendation': 'Consider increasing capacity for this appointment type'
            })
            
            # Department utilization analysis
            dept_utilization = departments_df.sort_values('utilization_rate', ascending=False)
            highest_utilization = dept_utilization.iloc[0]
            lowest_utilization = dept_utilization.iloc[-1]
            
            insights.append({
                'category': 'Department Utilization',
                'insight': f"'{highest_utilization['department_name']}' has highest utilization at {highest_utilization['utilization_rate']}%",
                'recommendation': 'Consider expanding capacity or redistributing workload'
            })
            
            insights.append({
                'category': 'Department Utilization',
                'insight': f"'{lowest_utilization['department_name']}' has lowest utilization at {lowest_utilization['utilization_rate']}%",
                'recommendation': 'Consider marketing initiatives or cross-training staff'
            })
            
            # Wait time analysis
            avg_wait_time = appointments_df['wait_time_minutes'].mean()
            if avg_wait_time > 15:
                insights.append({
                    'category': 'Patient Experience',
                    'insight': f"Average wait time is {avg_wait_time:.1f} minutes, which is above target",
                    'recommendation': 'Implement appointment scheduling optimization and staff training'
                })
            
            # Satisfaction analysis
            avg_satisfaction = appointments_df['satisfaction_score'].mean()
            if avg_satisfaction < 4.0:
                insights.append({
                    'category': 'Patient Experience',
                    'insight': f"Average satisfaction score is {avg_satisfaction:.1f}/5.0, below target",
                    'recommendation': 'Conduct patient feedback surveys and implement improvement initiatives'
                })
            
            # Revenue analysis
            total_revenue = appointments_df['cost'].sum()
            avg_revenue_per_appointment = appointments_df['cost'].mean()
            
            insights.append({
                'category': 'Financial Performance',
                'insight': f"Total revenue: ${total_revenue:,.2f}, Average per appointment: ${avg_revenue_per_appointment:.2f}",
                'recommendation': 'Focus on high-value appointment types and optimize scheduling'
            })
            
            # Doctor performance analysis
            doctor_performance = appointments_df.groupby('doctor_name').agg({
                'appointment_id': 'count',
                'satisfaction_score': 'mean'
            }).reset_index()
            
            top_doctor = doctor_performance.loc[doctor_performance['satisfaction_score'].idxmax()]
            insights.append({
                'category': 'Staff Performance',
                'insight': f"'{top_doctor['doctor_name']}' has highest patient satisfaction at {top_doctor['satisfaction_score']:.1f}/5.0",
                'recommendation': 'Use as benchmark for best practices training'
            })
            
            self.analytics_results['insights'] = insights
            logger.info("Business insights created successfully")
            
        except Exception as e:
            logger.error(f"Error creating insights: {str(e)}")
            raise
        finally:
            if self.connection:
                self.connection.close()
    
    def generate_reports(self):
        """Generate comprehensive analytics reports."""
        logger.info("Generating analytics reports...")
        
        try:
            # Combine all analytics results
            report = {
                'timestamp': datetime.now().isoformat(),
                'summary': self.analytics_results.get('kpis', {}),
                'trends': self.analytics_results.get('trends', {}),
                'insights': self.analytics_results.get('insights', []),
                'metadata': {
                    'total_records_analyzed': self.analytics_results.get('kpis', {}).get('total_appointments', 0),
                    'analysis_date': datetime.now().strftime('%Y-%m-%d'),
                    'version': '1.0.0'
                }
            }
            
            # Save report to file
            report_path = Path("data/processed/analytics_report.json")
            report_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            # Save summary CSV
            summary_df = pd.DataFrame(self.analytics_results.get('insights', []))
            if not summary_df.empty:
                summary_path = Path("data/processed/insights_summary.csv")
                summary_df.to_csv(summary_path, index=False)
            
            logger.info(f"Analytics reports saved to {report_path}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating reports: {str(e)}")
            raise
    
    def get_analytics_summary(self):
        """Get a summary of all analytics results."""
        return {
            'kpis_count': len(self.analytics_results.get('kpis', {})),
            'trends_available': list(self.analytics_results.get('trends', {}).keys()),
            'insights_count': len(self.analytics_results.get('insights', [])),
            'last_updated': datetime.now().isoformat()
        }
