"""
Healthcare Data Lifecycle Dashboard
Interactive Streamlit dashboard for healthcare appointment analytics.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.subplots as sp
import sqlite3
from pathlib import Path
import numpy as np
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(
    page_title="Healthcare Data Lifecycle Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

class HealthcareDashboard:
    """Interactive dashboard for healthcare analytics."""
    
    def __init__(self):
        self.database_path = Path("data/database/healthcare.db")
        self.connection = None
        
    def create_dashboard(self):
        """Create the main dashboard interface."""
        # Header
        st.title("🏥 Healthcare Data Lifecycle Dashboard")
        st.markdown("### Complete Data Pipeline: From Capture to Visualization")
        st.markdown("---")
        
        # Sidebar
        self._create_sidebar()
        
        # Main content
        if self._check_database():
            self._display_overview_metrics()
            self._display_appointment_trends()
            self._display_department_analysis()
            self._display_doctor_performance()
            self._display_patient_insights()
            self._display_revenue_analysis()
        else:
            st.error("⚠️ Database not found. Please run the ETL pipeline first.")
            st.info("Run: `python main.py etl` to create the database.")
    
    def _create_sidebar(self):
        """Create the sidebar with filters and controls."""
        st.sidebar.header("📊 Dashboard Controls")
        
        # Date range filter
        st.sidebar.subheader("📅 Date Range")
        date_option = st.sidebar.selectbox(
            "Select Date Range",
            ["Last 7 Days", "Last 30 Days", "Last 90 Days", "All Time"]
        )
        
        # Department filter
        st.sidebar.subheader("🏥 Department Filter")
        departments = self._get_departments()
        selected_departments = st.sidebar.multiselect(
            "Select Departments",
            departments,
            default=departments[:5]
        )
        
        # Doctor filter
        st.sidebar.subheader("👨‍⚕️ Doctor Filter")
        doctors = self._get_doctors()
        selected_doctors = st.sidebar.multiselect(
            "Select Doctors",
            doctors,
            default=doctors[:5]
        )
        
        # Store filters in session state
        st.session_state.date_filter = date_option
        st.session_state.departments = selected_departments
        st.session_state.doctors = selected_doctors
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.rerun()
    
    def _check_database(self):
        """Check if database exists and is accessible."""
        return self.database_path.exists()
    
    def _get_departments(self):
        """Get list of departments from database."""
        try:
            self.connection = sqlite3.connect(self.database_path)
            query = "SELECT DISTINCT department_name FROM departments ORDER BY department_name"
            df = pd.read_sql(query, self.connection)
            return df['department_name'].tolist()
        except:
            return ["Cardiology", "Orthopedics", "Dermatology", "Primary Care", "Neurology"]
        finally:
            if self.connection:
                self.connection.close()
    
    def _get_doctors(self):
        """Get list of doctors from database."""
        try:
            self.connection = sqlite3.connect(self.database_path)
            query = "SELECT DISTINCT doctor_name FROM doctors ORDER BY doctor_name"
            df = pd.read_sql(query, self.connection)
            return df['doctor_name'].tolist()
        except:
            return ["Dr. Sarah Johnson", "Dr. Michael Chen", "Dr. Lisa Rodriguez"]
        finally:
            if self.connection:
                self.connection.close()
    
    def _display_overview_metrics(self):
        """Display key performance indicators."""
        st.header("📈 Overview Metrics")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Load data
            appointments_df = pd.read_sql("SELECT * FROM appointments", self.connection)
            doctors_df = pd.read_sql("SELECT * FROM doctors", self.connection)
            departments_df = pd.read_sql("SELECT * FROM departments", self.connection)
            
            # Calculate metrics
            total_appointments = len(appointments_df)
            confirmed_appointments = len(appointments_df[appointments_df['status'] == 'Confirmed'])
            total_revenue = appointments_df['cost'].sum()
            avg_satisfaction = appointments_df['satisfaction_score'].mean()
            avg_wait_time = appointments_df['wait_time_minutes'].mean()
            
            # Display metrics in columns
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.metric("Total Appointments", f"{total_appointments:,}")
            
            with col2:
                st.metric("Confirmed", f"{confirmed_appointments:,}")
            
            with col3:
                st.metric("Total Revenue", f"${total_revenue:,.0f}")
            
            with col4:
                st.metric("Avg Satisfaction", f"{avg_satisfaction:.1f}/5.0")
            
            with col5:
                st.metric("Avg Wait Time", f"{avg_wait_time:.1f} min")
            
        except Exception as e:
            st.error(f"Error loading overview metrics: {str(e)}")
        finally:
            if self.connection:
                self.connection.close()
    
    def _display_appointment_trends(self):
        """Display appointment trends over time."""
        st.header("📅 Appointment Trends")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Load appointments data
            query = """
                SELECT appointment_date, COUNT(*) as appointment_count, 
                       SUM(cost) as daily_revenue, AVG(wait_time_minutes) as avg_wait_time
                FROM appointments 
                GROUP BY appointment_date 
                ORDER BY appointment_date
            """
            trends_df = pd.read_sql(query, self.connection)
            trends_df['appointment_date'] = pd.to_datetime(trends_df['appointment_date'])
            
            # Create subplots
            fig = sp.make_subplots(
                rows=2, cols=2,
                subplot_titles=('Daily Appointments', 'Daily Revenue', 'Wait Time Trends', 'Appointment Volume by Day of Week'),
                specs=[[{"secondary_y": False}, {"secondary_y": False}],
                       [{"secondary_y": False}, {"secondary_y": False}]]
            )
            
            # Daily appointments
            fig.add_trace(
                go.Scatter(x=trends_df['appointment_date'], y=trends_df['appointment_count'],
                          mode='lines+markers', name='Appointments', line=dict(color='blue')),
                row=1, col=1
            )
            
            # Daily revenue
            fig.add_trace(
                go.Scatter(x=trends_df['appointment_date'], y=trends_df['daily_revenue'],
                          mode='lines+markers', name='Revenue', line=dict(color='green')),
                row=1, col=2
            )
            
            # Wait time trends
            fig.add_trace(
                go.Scatter(x=trends_df['appointment_date'], y=trends_df['avg_wait_time'],
                          mode='lines+markers', name='Wait Time', line=dict(color='red')),
                row=2, col=1
            )
            
            # Day of week analysis
            day_week_query = """
                SELECT day_of_week, COUNT(*) as count
                FROM appointments 
                GROUP BY day_of_week
                ORDER BY count DESC
            """
            day_week_df = pd.read_sql(day_week_query, self.connection)
            
            fig.add_trace(
                go.Bar(x=day_week_df['day_of_week'], y=day_week_df['count'],
                      name='Day of Week', marker_color='purple'),
                row=2, col=2
            )
            
            fig.update_layout(height=600, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading appointment trends: {str(e)}")
        finally:
            if self.connection:
                self.connection.close()
    
    def _display_department_analysis(self):
        """Display department performance analysis."""
        st.header("🏥 Department Performance")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Department metrics
            dept_query = """
                SELECT d.department_name, d.capacity, d.current_occupancy, d.utilization_rate,
                       COUNT(a.appointment_id) as appointment_count,
                       AVG(a.satisfaction_score) as avg_satisfaction,
                       SUM(a.cost) as total_revenue
                FROM departments d
                LEFT JOIN appointments a ON d.department_name = a.department
                GROUP BY d.department_name
                ORDER BY d.utilization_rate DESC
            """
            dept_df = pd.read_sql(dept_query, self.connection)
            
            # Create department comparison chart
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=dept_df['department_name'],
                y=dept_df['utilization_rate'],
                name='Utilization Rate (%)',
                marker_color='lightblue'
            ))
            
            fig.add_trace(go.Bar(
                x=dept_df['department_name'],
                y=dept_df['avg_satisfaction'] * 20,  # Scale to 0-100 for comparison
                name='Satisfaction Score (scaled)',
                marker_color='lightgreen'
            ))
            
            fig.update_layout(
                title='Department Performance Comparison',
                xaxis_title='Department',
                yaxis_title='Percentage',
                barmode='group',
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Department details table
            st.subheader("Department Details")
            display_df = dept_df[['department_name', 'utilization_rate', 'appointment_count', 
                                'avg_satisfaction', 'total_revenue']].copy()
            display_df.columns = ['Department', 'Utilization (%)', 'Appointments', 'Avg Satisfaction', 'Revenue ($)']
            display_df['Utilization (%)'] = display_df['Utilization (%)'].round(2)
            display_df['Avg Satisfaction'] = display_df['Avg Satisfaction'].round(2)
            display_df['Revenue ($)'] = display_df['Revenue ($)'].round(0)
            
            st.dataframe(display_df, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading department analysis: {str(e)}")
        finally:
            if self.connection:
                self.connection.close()
    
    def _display_doctor_performance(self):
        """Display doctor performance metrics."""
        st.header("👨‍⚕️ Doctor Performance")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Doctor performance metrics
            doctor_query = """
                SELECT d.doctor_name, d.specialty, d.experience_years, d.rating,
                       COUNT(a.appointment_id) as appointment_count,
                       AVG(a.satisfaction_score) as avg_satisfaction,
                       AVG(a.wait_time_minutes) as avg_wait_time,
                       SUM(a.cost) as total_revenue
                FROM doctors d
                LEFT JOIN appointments a ON d.doctor_name = a.doctor_name
                GROUP BY d.doctor_name
                ORDER BY avg_satisfaction DESC
            """
            doctor_df = pd.read_sql(doctor_query, self.connection)
            
            # Create doctor performance chart
            fig = px.scatter(
                doctor_df,
                x='appointment_count',
                y='avg_satisfaction',
                size='total_revenue',
                color='specialty',
                hover_data=['doctor_name', 'experience_years', 'rating'],
                title='Doctor Performance: Appointments vs Satisfaction vs Revenue'
            )
            
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
            
            # Top performing doctors
            st.subheader("Top Performing Doctors")
            top_doctors = doctor_df.nlargest(5, 'avg_satisfaction')
            display_df = top_doctors[['doctor_name', 'specialty', 'avg_satisfaction', 
                                    'appointment_count', 'total_revenue']].copy()
            display_df.columns = ['Doctor', 'Specialty', 'Avg Satisfaction', 'Appointments', 'Revenue ($)']
            display_df['Avg Satisfaction'] = display_df['Avg Satisfaction'].round(2)
            display_df['Revenue ($)'] = display_df['Revenue ($)'].round(0)
            
            st.dataframe(display_df, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading doctor performance: {str(e)}")
        finally:
            if self.connection:
                self.connection.close()
    
    def _display_patient_insights(self):
        """Display patient demographics and insights."""
        st.header("👥 Patient Insights")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Patient demographics
            demo_query = """
                SELECT patient_age, patient_gender, appointment_type,
                       COUNT(*) as count, AVG(satisfaction_score) as avg_satisfaction
                FROM appointments
                GROUP BY patient_age, patient_gender, appointment_type
            """
            demo_df = pd.read_sql(demo_query, self.connection)
            
            # Create subplots for demographics
            col1, col2 = st.columns(2)
            
            with col1:
                # Age distribution
                age_query = "SELECT patient_age, COUNT(*) as count FROM appointments GROUP BY patient_age ORDER BY patient_age"
                age_df = pd.read_sql(age_query, self.connection)
                
                fig_age = px.bar(
                    age_df,
                    x='patient_age',
                    y='count',
                    title='Patient Age Distribution',
                    labels={'patient_age': 'Age', 'count': 'Number of Patients'}
                )
                st.plotly_chart(fig_age, use_container_width=True)
            
            with col2:
                # Gender distribution
                gender_query = "SELECT patient_gender, COUNT(*) as count FROM appointments GROUP BY patient_gender"
                gender_df = pd.read_sql(gender_query, self.connection)
                
                fig_gender = px.pie(
                    gender_df,
                    values='count',
                    names='patient_gender',
                    title='Patient Gender Distribution'
                )
                st.plotly_chart(fig_gender, use_container_width=True)
            
            # Appointment type analysis
            st.subheader("Appointment Type Analysis")
            type_query = """
                SELECT appointment_type, COUNT(*) as count, AVG(cost) as avg_cost,
                       AVG(satisfaction_score) as avg_satisfaction
                FROM appointments
                GROUP BY appointment_type
                ORDER BY count DESC
            """
            type_df = pd.read_sql(type_query, self.connection)
            
            fig_type = px.bar(
                type_df,
                x='appointment_type',
                y=['count', 'avg_cost'],
                title='Appointment Types: Count and Average Cost',
                barmode='group'
            )
            st.plotly_chart(fig_type, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading patient insights: {str(e)}")
        finally:
            if self.connection:
                self.connection.close()
    
    def _display_revenue_analysis(self):
        """Display revenue analysis and financial insights."""
        st.header("💰 Revenue Analysis")
        
        try:
            self.connection = sqlite3.connect(self.database_path)
            
            # Revenue by department
            revenue_query = """
                SELECT department, SUM(cost) as total_revenue, COUNT(*) as appointment_count,
                       AVG(cost) as avg_revenue_per_appointment
                FROM appointments
                GROUP BY department
                ORDER BY total_revenue DESC
            """
            revenue_df = pd.read_sql(revenue_query, self.connection)
            
            # Create revenue chart
            fig = px.bar(
                revenue_df,
                x='department',
                y='total_revenue',
                title='Total Revenue by Department',
                labels={'total_revenue': 'Revenue ($)', 'department': 'Department'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Revenue metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                total_rev = revenue_df['total_revenue'].sum()
                st.metric("Total Revenue", f"${total_rev:,.0f}")
            
            with col2:
                avg_rev_per_apt = revenue_df['avg_revenue_per_appointment'].mean()
                st.metric("Avg Revenue per Appointment", f"${avg_rev_per_apt:.0f}")
            
            with col3:
                top_dept = revenue_df.iloc[0]['department']
                top_rev = revenue_df.iloc[0]['total_revenue']
                st.metric("Top Revenue Department", f"{top_dept}: ${top_rev:,.0f}")
            
            # Revenue details table
            st.subheader("Revenue Details by Department")
            display_df = revenue_df.copy()
            display_df.columns = ['Department', 'Total Revenue ($)', 'Appointments', 'Avg Revenue per Appointment ($)']
            display_df['Total Revenue ($)'] = display_df['Total Revenue ($)'].round(0)
            display_df['Avg Revenue per Appointment ($)'] = display_df['Avg Revenue per Appointment ($)'].round(0)
            
            st.dataframe(display_df, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading revenue analysis: {str(e)}")
        finally:
            if self.connection:
                self.connection.close()

def main():
    """Main function to run the dashboard."""
    dashboard = HealthcareDashboard()
    dashboard.create_dashboard()

if __name__ == "__main__":
    main()
