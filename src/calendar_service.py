"""
Calendar integration service for checking availability
"""
import os
from datetime import datetime, timedelta
from typing import List, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .models import CalendarEvent


class CalendarService:
    """Service for Google Calendar integration"""
    
    SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']
    
    def __init__(self, credentials_file: str = 'credentials.json'):
        self.credentials_file = credentials_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Calendar API"""
        creds = None
        
        # Load existing token
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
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
                    print(f"Warning: {self.credentials_file} not found. Using mock calendar service.")
                    self.service = None
                    return
            
            # Save credentials for next run
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('calendar', 'v3', credentials=creds)
        except Exception as e:
            print(f"Failed to build calendar service: {e}")
            self.service = None
    
    def check_availability(self, start_time: datetime, end_time: datetime, 
                          calendar_id: str = 'primary') -> CalendarEvent:
        """Check if a time slot is available"""
        if not self.service:
            # Mock availability for demo purposes
            return CalendarEvent(
                start_time=start_time,
                end_time=end_time,
                is_available=True,
                event_title=None
            )
        
        try:
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=start_time.isoformat(),
                timeMax=end_time.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if events:
                # Time slot is not available
                return CalendarEvent(
                    start_time=start_time,
                    end_time=end_time,
                    is_available=False,
                    event_title=events[0].get('summary', 'Busy')
                )
            else:
                # Time slot is available
                return CalendarEvent(
                    start_time=start_time,
                    end_time=end_time,
                    is_available=True,
                    event_title=None
                )
        
        except HttpError as error:
            print(f'An error occurred: {error}')
            # Return available by default if error
            return CalendarEvent(
                start_time=start_time,
                end_time=end_time,
                is_available=True,
                event_title=None
            )
    
    def get_available_slots(self, date: datetime, preferred_times: List[str], 
                           duration_hours: int = 2) -> List[CalendarEvent]:
        """Get available time slots for a given date"""
        available_slots = []
        
        for time_str in preferred_times:
            try:
                hour, minute = map(int, time_str.split(':'))
                start_time = date.replace(hour=hour, minute=minute, second=0, microsecond=0)
                end_time = start_time + timedelta(hours=duration_hours)
                
                availability = self.check_availability(start_time, end_time)
                if availability.is_available:
                    available_slots.append(availability)
            
            except ValueError:
                print(f"Invalid time format: {time_str}")
                continue
        
        return available_slots
