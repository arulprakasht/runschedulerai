"""
Google Sheets integration for logging runs and tracking progress
"""
import os
import csv
from datetime import datetime
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pandas as pd

from .models import Run, RunPlan, RunStatus


class SheetsService:
    """Service for Google Sheets integration and CSV backup"""
    
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self, credentials_file: str = 'credentials.json', 
                 csv_backup_path: str = 'run_logs.csv'):
        self.credentials_file = credentials_file
        self.csv_backup_path = csv_backup_path
        self.service = None
        self.spreadsheet_id = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        creds = None
        
        # Load existing token
        if os.path.exists('sheets_token.json'):
            creds = Credentials.from_authorized_user_file('sheets_token.json', self.SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if os.path.exists(self.credentials_file):
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES)
                    creds = flow.run_local_server(port=0)
                else:
                    print(f"Warning: {self.credentials_file} not found. Using CSV backup only.")
                    self.service = None
                    return
            
            # Save credentials for next run
            with open('sheets_token.json', 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('sheets', 'v4', credentials=creds)
        except Exception as e:
            print(f"Failed to build sheets service: {e}")
            self.service = None
    
    def create_run_tracking_sheet(self, sheet_name: str = "RunScheduler Tracking") -> Optional[str]:
        """Create a new Google Sheet for run tracking"""
        if not self.service:
            print("Google Sheets service not available. Using CSV backup.")
            return None
        
        try:
            # Create new spreadsheet
            spreadsheet = {
                'properties': {
                    'title': sheet_name
                },
                'sheets': [{
                    'properties': {
                        'title': 'Run Log'
                    }
                }]
            }
            
            result = self.service.spreadsheets().create(body=spreadsheet).execute()
            self.spreadsheet_id = result['spreadsheetId']
            
            # Set up headers
            headers = [
                'ID', 'Name', 'Date', 'Time', 'Distance (km)', 'Location', 
                'Type', 'Status', 'Registration URL', 'Notes', 'Created At', 'Updated At'
            ]
            
            self._write_to_sheet([headers], 'Run Log!A1')
            
            print(f"Created Google Sheet: {sheet_name}")
            print(f"Sheet ID: {self.spreadsheet_id}")
            print(f"URL: https://docs.google.com/spreadsheets/d/{self.spreadsheet_id}")
            
            return self.spreadsheet_id
            
        except HttpError as error:
            print(f'An error occurred creating sheet: {error}')
            return None
    
    def log_run(self, run: Run) -> bool:
        """Log a single run to Google Sheets and CSV"""
        success = True
        
        # Prepare run data
        run_data = [
            run.id, run.name, str(run.date), run.time, run.distance,
            run.location, run.run_type.value, run.status.value,
            run.registration_url or '', run.notes or '',
            run.created_at.isoformat(), run.updated_at.isoformat()
        ]
        
        # Log to Google Sheets
        if self.service and self.spreadsheet_id:
            try:
                self._append_to_sheet([run_data], 'Run Log')
                print(f"Logged run '{run.name}' to Google Sheets")
            except Exception as e:
                print(f"Failed to log to Google Sheets: {e}")
                success = False
        
        # Always log to CSV as backup
        self._log_to_csv(run_data)
        
        return success
    
    def log_multiple_runs(self, runs: List[Run]) -> int:
        """Log multiple runs at once"""
        logged_count = 0
        
        # Prepare all run data
        runs_data = []
        for run in runs:
            run_data = [
                run.id, run.name, str(run.date), run.time, run.distance,
                run.location, run.run_type.value, run.status.value,
                run.registration_url or '', run.notes or '',
                run.created_at.isoformat(), run.updated_at.isoformat()
            ]
            runs_data.append(run_data)
        
        # Log to Google Sheets
        if self.service and self.spreadsheet_id:
            try:
                self._append_to_sheet(runs_data, 'Run Log')
                print(f"Logged {len(runs)} runs to Google Sheets")
                logged_count = len(runs)
            except Exception as e:
                print(f"Failed to log to Google Sheets: {e}")
        
        # Log to CSV as backup
        for run_data in runs_data:
            self._log_to_csv(run_data)
        
        return logged_count
    
    def update_run_status(self, run_id: str, new_status: RunStatus) -> bool:
        """Update the status of a specific run"""
        if not self.service or not self.spreadsheet_id:
            return self._update_csv_status(run_id, new_status)
        
        try:
            # Find the run in the sheet
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range='Run Log!A:L'
            ).execute()
            
            values = result.get('values', [])
            
            for i, row in enumerate(values[1:], start=2):  # Skip header row
                if len(row) > 0 and row[0] == run_id:
                    # Update status column (column H, index 7)
                    update_range = f'Run Log!H{i}'
                    self.service.spreadsheets().values().update(
                        spreadsheetId=self.spreadsheet_id,
                        range=update_range,
                        valueInputOption='RAW',
                        body={'values': [[new_status.value]]}
                    ).execute()
                    
                    # Update timestamp column (column L, index 11)
                    timestamp_range = f'Run Log!L{i}'
                    self.service.spreadsheets().values().update(
                        spreadsheetId=self.spreadsheet_id,
                        range=timestamp_range,
                        valueInputOption='RAW',
                        body={'values': [[datetime.now().isoformat()]]}
                    ).execute()
                    
                    print(f"Updated run {run_id} status to {new_status.value}")
                    return True
            
            print(f"Run {run_id} not found in sheet")
            return False
            
        except HttpError as error:
            print(f'An error occurred updating run status: {error}')
            return False
    
    def get_run_statistics(self) -> Dict[str, Any]:
        """Get statistics from logged runs"""
        stats = {
            'total_runs': 0,
            'completed_runs': 0,
            'total_distance': 0.0,
            'avg_distance': 0.0,
            'runs_by_type': {},
            'runs_by_status': {}
        }
        
        # Try to get from Google Sheets first
        if self.service and self.spreadsheet_id:
            try:
                result = self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range='Run Log!A:L'
                ).execute()
                
                values = result.get('values', [])
                if len(values) > 1:  # Has data beyond headers
                    return self._calculate_stats_from_data(values[1:])
            except Exception as e:
                print(f"Error reading from Google Sheets: {e}")
        
        # Fallback to CSV
        return self._calculate_stats_from_csv()
    
    def _write_to_sheet(self, data: List[List], range_name: str):
        """Write data to Google Sheet"""
        if not self.service or not self.spreadsheet_id:
            return
        
        body = {'values': data}
        self.service.spreadsheets().values().update(
            spreadsheetId=self.spreadsheet_id,
            range=range_name,
            valueInputOption='RAW',
            body=body
        ).execute()
    
    def _append_to_sheet(self, data: List[List], sheet_name: str):
        """Append data to Google Sheet"""
        if not self.service or not self.spreadsheet_id:
            return
        
        body = {'values': data}
        self.service.spreadsheets().values().append(
            spreadsheetId=self.spreadsheet_id,
            range=f'{sheet_name}!A:L',
            valueInputOption='RAW',
            insertDataOption='INSERT_ROWS',
            body=body
        ).execute()
    
    def _log_to_csv(self, run_data: List):
        """Log run data to CSV file"""
        file_exists = os.path.exists(self.csv_backup_path)
        
        with open(self.csv_backup_path, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header if file is new
            if not file_exists:
                headers = [
                    'ID', 'Name', 'Date', 'Time', 'Distance (km)', 'Location',
                    'Type', 'Status', 'Registration URL', 'Notes', 'Created At', 'Updated At'
                ]
                writer.writerow(headers)
            
            writer.writerow(run_data)
        
        print(f"Logged run to CSV: {self.csv_backup_path}")
    
    def _update_csv_status(self, run_id: str, new_status: RunStatus) -> bool:
        """Update run status in CSV file"""
        if not os.path.exists(self.csv_backup_path):
            return False
        
        # Read CSV
        df = pd.read_csv(self.csv_backup_path)
        
        # Update status
        mask = df['ID'] == run_id
        if mask.any():
            df.loc[mask, 'Status'] = new_status.value
            df.loc[mask, 'Updated At'] = datetime.now().isoformat()
            
            # Write back to CSV
            df.to_csv(self.csv_backup_path, index=False)
            print(f"Updated run {run_id} status to {new_status.value} in CSV")
            return True
        
        return False
    
    def _calculate_stats_from_data(self, data: List[List]) -> Dict[str, Any]:
        """Calculate statistics from sheet data"""
        stats = {
            'total_runs': len(data),
            'completed_runs': 0,
            'total_distance': 0.0,
            'avg_distance': 0.0,
            'runs_by_type': {},
            'runs_by_status': {}
        }
        
        for row in data:
            if len(row) >= 8:
                try:
                    distance = float(row[4])
                    run_type = row[6]
                    status = row[7]
                    
                    stats['total_distance'] += distance
                    
                    if status == 'completed':
                        stats['completed_runs'] += 1
                    
                    # Count by type
                    stats['runs_by_type'][run_type] = stats['runs_by_type'].get(run_type, 0) + 1
                    
                    # Count by status
                    stats['runs_by_status'][status] = stats['runs_by_status'].get(status, 0) + 1
                    
                except (ValueError, IndexError):
                    continue
        
        if stats['total_runs'] > 0:
            stats['avg_distance'] = round(stats['total_distance'] / stats['total_runs'], 2)
        
        return stats
    
    def _calculate_stats_from_csv(self) -> Dict[str, Any]:
        """Calculate statistics from CSV file"""
        stats = {
            'total_runs': 0,
            'completed_runs': 0,
            'total_distance': 0.0,
            'avg_distance': 0.0,
            'runs_by_type': {},
            'runs_by_status': {}
        }
        
        if not os.path.exists(self.csv_backup_path):
            return stats
        
        try:
            df = pd.read_csv(self.csv_backup_path)
            
            stats['total_runs'] = len(df)
            stats['completed_runs'] = len(df[df['Status'] == 'completed'])
            stats['total_distance'] = df['Distance (km)'].sum()
            stats['avg_distance'] = round(df['Distance (km)'].mean(), 2) if len(df) > 0 else 0.0
            
            stats['runs_by_type'] = df['Type'].value_counts().to_dict()
            stats['runs_by_status'] = df['Status'].value_counts().to_dict()
            
        except Exception as e:
            print(f"Error calculating stats from CSV: {e}")
        
        return stats
