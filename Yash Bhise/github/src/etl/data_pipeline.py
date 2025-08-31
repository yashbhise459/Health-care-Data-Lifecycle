"""
ETL Pipeline for Healthcare Data Lifecycle
Handles data extraction, transformation, and loading.
"""

import pandas as pd
import sqlite3
import logging
from pathlib import Path
from datetime import datetime
import numpy as np

logger = logging.getLogger(__name__)

class DataPipeline:
    """
    ETL Pipeline for healthcare appointment data.
    """
    
    def __init__(self):
        self.raw_data_path = Path("data/raw")
        self.processed_data_path = Path("data/processed")
        self.database_path = Path("data/database/healthcare.db")
        self.connection = None
        
    def extract_data(self):
        """Extract data from various sources."""
        logger.info("Starting data extraction...")
        
        try:
            # Extract appointments data
            self.appointments_df = pd.read_csv("appointments.csv")
            logger.info(f"Extracted {len(self.appointments_df)} appointment records")
            
            # Create additional sample data
            self._create_doctors_data()
            self._create_departments_data()
            self._create_patients_data()
            
            logger.info("Data extraction completed successfully")
            
        except Exception as e:
            logger.error(f"Error in data extraction: {str(e)}")
            raise
    
    def transform_data(self):
        """Transform and clean the extracted data."""
        logger.info("Starting data transformation...")
        
        try:
            # Clean appointments data
            self.appointments_df = self._clean_appointments_data()
            
            # Clean doctors data
            self.doctors_df = self._clean_doctors_data()
            
            # Clean departments data
            self.departments_df = self._clean_departments_data()
            
            # Clean patients data
            self.patients_df = self._clean_patients_data()
            
            # Create derived fields
            self._create_derived_fields()
            
            logger.info("Data transformation completed successfully")
            
        except Exception as e:
            logger.error(f"Error in data transformation: {str(e)}")
            raise
    
    def load_data(self):
        """Load transformed data into the database."""
        logger.info("Starting data loading...")
        
        try:
            # Create database connection
            self._create_database()
            
            # Load data into tables
            self._load_appointments()
            self._load_doctors()
            self._load_departments()
            self._load_patients()
            
            # Create indexes for performance
            self._create_indexes()
            
            # Close connection
            if self.connection:
                self.connection.close()
            
            logger.info("Data loading completed successfully")
            
        except Exception as e:
            logger.error(f"Error in data loading: {str(e)}")
            raise
    
    def _create_doctors_data(self):
        """Create sample doctors data."""
        doctors_data = {
            'doctor_id': ['DOC001', 'DOC002', 'DOC003', 'DOC004', 'DOC005', 'DOC006', 'DOC007', 'DOC008', 'DOC009', 'DOC010'],
            'doctor_name': ['Dr. Sarah Johnson', 'Dr. Michael Chen', 'Dr. Lisa Rodriguez', 'Dr. David Thompson', 'Dr. Amanda Lee', 
                           'Dr. James Wilson', 'Dr. Rachel Green', 'Dr. Kevin Park', 'Dr. Maria Gonzalez', 'Dr. Thomas Brown'],
            'specialty': ['Cardiology', 'Orthopedics', 'Dermatology', 'Family Medicine', 'Neurology', 
                         'Oncology', 'Endocrinology', 'Pediatrics', 'General Surgery', 'Obstetrics'],
            'department': ['Cardiology', 'Orthopedics', 'Dermatology', 'Primary Care', 'Neurology', 
                          'Oncology', 'Endocrinology', 'Pediatrics', 'Surgery', 'Women\'s Health'],
            'experience_years': [15, 12, 8, 20, 10, 18, 14, 16, 22, 19],
            'qualification': ['MD, FACC', 'MD, FACS', 'MD, FAAD', 'MD, FAAFP', 'MD, PhD', 
                             'MD, FACP', 'MD, FACE', 'MD, FAAP', 'MD, FACS', 'MD, FACOG']
        }
        self.doctors_df = pd.DataFrame(doctors_data)
    
    def _create_departments_data(self):
        """Create sample departments data."""
        departments_data = {
            'department_id': ['DEPT001', 'DEPT002', 'DEPT003', 'DEPT004', 'DEPT005', 'DEPT006', 'DEPT007', 'DEPT008', 'DEPT009', 'DEPT010'],
            'department_name': ['Cardiology', 'Orthopedics', 'Dermatology', 'Primary Care', 'Neurology', 
                              'Oncology', 'Endocrinology', 'Pediatrics', 'Surgery', 'Women\'s Health'],
            'floor': [2, 1, 3, 1, 4, 5, 2, 1, 1, 3],
            'capacity': [50, 40, 30, 100, 35, 25, 45, 60, 80, 55],
            'head_doctor': ['Dr. Sarah Johnson', 'Dr. Michael Chen', 'Dr. Lisa Rodriguez', 'Dr. David Thompson', 'Dr. Amanda Lee', 
                           'Dr. James Wilson', 'Dr. Rachel Green', 'Dr. Kevin Park', 'Dr. Maria Gonzalez', 'Dr. Thomas Brown'],
            'budget': [500000, 400000, 300000, 800000, 350000, 600000, 450000, 550000, 700000, 500000]
        }
        self.departments_df = pd.DataFrame(departments_data)
    
    def _create_patients_data(self):
        """Create sample patients data."""
        # Get unique patient information from appointments
        unique_patients = self.appointments_df[['patient_name', 'patient_age', 'patient_gender']].drop_duplicates()
        
        # Create patient IDs for each unique patient
        patient_ids = [f'PT{i:03d}' for i in range(1, len(unique_patients) + 1)]
        
        patients_data = {
            'patient_id': patient_ids,
            'patient_name': unique_patients['patient_name'].tolist(),
            'patient_age': unique_patients['patient_age'].tolist(),
            'patient_gender': unique_patients['patient_gender'].tolist(),
            'phone': [f'+1-555-{np.random.randint(100, 999)}-{np.random.randint(1000, 9999)}' for _ in range(len(unique_patients))],
            'email': [f'patient{i}@email.com' for i in range(1, len(unique_patients) + 1)],
            'address': [f'{np.random.randint(100, 9999)} Main St, City, State {np.random.randint(10000, 99999)}' for _ in range(len(unique_patients))],
            'insurance_provider': ['Blue Cross', 'Aetna', 'Cigna', 'UnitedHealth', 'Humana'] * (len(unique_patients) // 5 + 1),
            'emergency_contact': [f'Emergency Contact {i}' for i in range(1, len(unique_patients) + 1)]
        }
        
        # Ensure all arrays have the same length
        min_length = min(len(v) for v in patients_data.values())
        for key in patients_data:
            patients_data[key] = patients_data[key][:min_length]
            
        self.patients_df = pd.DataFrame(patients_data)
    
    def _clean_appointments_data(self):
        """Clean and validate appointments data."""
        df = self.appointments_df.copy()
        
        # Convert date and time columns
        df['appointment_date'] = pd.to_datetime(df['appointment_date'])
        df['appointment_time'] = pd.to_datetime(df['appointment_time'], format='%H:%M:%S').dt.time
        
        # Add appointment duration (random 15, 30, 45, or 60 minutes)
        df['duration_minutes'] = np.random.choice([15, 30, 45, 60], size=len(df))
        
        # Add wait time (random 0-30 minutes)
        df['wait_time_minutes'] = np.random.randint(0, 31, size=len(df))
        
        # Add cost (based on appointment type)
        cost_mapping = {'Check-up': 150, 'Consultation': 200, 'Procedure': 500, 'Follow-up': 100}
        df['cost'] = df['appointment_type'].map(cost_mapping)
        
        # Add satisfaction score (random 1-5)
        df['satisfaction_score'] = np.random.randint(1, 6, size=len(df))
        
        return df
    
    def _clean_doctors_data(self):
        """Clean doctors data."""
        df = self.doctors_df.copy()
        
        # Add availability status
        df['availability_status'] = np.random.choice(['Available', 'Busy', 'On Leave'], size=len(df), p=[0.7, 0.2, 0.1])
        
        # Add rating (random 3.5-5.0)
        df['rating'] = np.random.uniform(3.5, 5.0, size=len(df)).round(1)
        
        return df
    
    def _clean_departments_data(self):
        """Clean departments data."""
        df = self.departments_df.copy()
        
        # Add current occupancy
        df['current_occupancy'] = np.random.randint(20, df['capacity'] + 1, size=len(df))
        
        # Calculate utilization rate
        df['utilization_rate'] = (df['current_occupancy'] / df['capacity'] * 100).round(2)
        
        return df
    
    def _clean_patients_data(self):
        """Clean patients data."""
        df = self.patients_df.copy()
        
        # Add registration date
        df['registration_date'] = pd.date_range(start='2020-01-01', periods=len(df), freq='D')
        
        # Add last visit date
        df['last_visit_date'] = pd.date_range(start='2024-01-01', periods=len(df), freq='D')
        
        return df
    
    def _create_derived_fields(self):
        """Create additional derived fields for analysis."""
        # Add day of week to appointments
        self.appointments_df['day_of_week'] = self.appointments_df['appointment_date'].dt.day_name()
        
        # Add month and year
        self.appointments_df['month'] = self.appointments_df['appointment_date'].dt.month
        self.appointments_df['year'] = self.appointments_df['appointment_date'].dt.year
        
        # Add appointment status category
        self.appointments_df['status_category'] = np.where(
            self.appointments_df['status'] == 'Confirmed', 'Active', 'Pending'
        )
    
    def _create_database(self):
        """Create SQLite database and tables."""
        self.connection = sqlite3.connect(self.database_path)
        cursor = self.connection.cursor()
        
        # Create appointments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                appointment_id TEXT PRIMARY KEY,
                patient_id TEXT,
                patient_name TEXT,
                patient_age INTEGER,
                patient_gender TEXT,
                appointment_date DATE,
                appointment_time TIME,
                appointment_type TEXT,
                doctor_name TEXT,
                doctor_specialty TEXT,
                department TEXT,
                status TEXT,
                notes TEXT,
                duration_minutes INTEGER,
                wait_time_minutes INTEGER,
                cost REAL,
                satisfaction_score INTEGER,
                day_of_week TEXT,
                month INTEGER,
                year INTEGER,
                status_category TEXT
            )
        ''')
        
        # Create doctors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS doctors (
                doctor_id TEXT PRIMARY KEY,
                doctor_name TEXT,
                specialty TEXT,
                department TEXT,
                experience_years INTEGER,
                qualification TEXT,
                availability_status TEXT,
                rating REAL
            )
        ''')
        
        # Create departments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS departments (
                department_id TEXT PRIMARY KEY,
                department_name TEXT,
                floor INTEGER,
                capacity INTEGER,
                head_doctor TEXT,
                budget REAL,
                current_occupancy INTEGER,
                utilization_rate REAL
            )
        ''')
        
        # Create patients table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                patient_id TEXT PRIMARY KEY,
                patient_name TEXT,
                patient_age INTEGER,
                patient_gender TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                insurance_provider TEXT,
                emergency_contact TEXT,
                registration_date DATE,
                last_visit_date DATE
            )
        ''')
        
        self.connection.commit()
        logger.info("Database and tables created successfully")
    
    def _load_appointments(self):
        """Load appointments data into database."""
        self.appointments_df.to_sql('appointments', self.connection, if_exists='replace', index=False)
        logger.info(f"Loaded {len(self.appointments_df)} appointment records")
    
    def _load_doctors(self):
        """Load doctors data into database."""
        self.doctors_df.to_sql('doctors', self.connection, if_exists='replace', index=False)
        logger.info(f"Loaded {len(self.doctors_df)} doctor records")
    
    def _load_departments(self):
        """Load departments data into database."""
        self.departments_df.to_sql('departments', self.connection, if_exists='replace', index=False)
        logger.info(f"Loaded {len(self.departments_df)} department records")
    
    def _load_patients(self):
        """Load patients data into database."""
        self.patients_df.to_sql('patients', self.connection, if_exists='replace', index=False)
        logger.info(f"Loaded {len(self.patients_df)} patient records")
    
    def _create_indexes(self):
        """Create database indexes for performance."""
        cursor = self.connection.cursor()
        
        indexes = [
            'CREATE INDEX IF NOT EXISTS idx_appointments_date ON appointments(appointment_date)',
            'CREATE INDEX IF NOT EXISTS idx_appointments_doctor ON appointments(doctor_name)',
            'CREATE INDEX IF NOT EXISTS idx_appointments_department ON appointments(department)',
            'CREATE INDEX IF NOT EXISTS idx_appointments_status ON appointments(status)',
            'CREATE INDEX IF NOT EXISTS idx_doctors_specialty ON doctors(specialty)',
            'CREATE INDEX IF NOT EXISTS idx_departments_name ON departments(department_name)'
        ]
        
        for index_sql in indexes:
            cursor.execute(index_sql)
        
        self.connection.commit()
        logger.info("Database indexes created successfully")
