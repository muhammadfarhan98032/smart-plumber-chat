import gspread
from oauth2client.service_account import ServiceAccountCredentials
import logging
import datetime


class GoogleSheetManager:
    def __init__(self):
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
        client = gspread.authorize(creds)
        
        # Try to open the spreadsheet
        try:
            self.sheet = client.open("Plumber Leads").worksheet("Leads")
        except gspread.exceptions.SpreadsheetNotFound:
            logging.warning("Spreadsheet 'Plumber Leads' not found. Creating new one.")
            # Create a new spreadsheet and worksheet if not found
            spreadsheet = client.create("Plumber Leads")
            self.sheet = spreadsheet.add_worksheet(title="Leads", rows="100", cols="20")
            logging.info("Created new spreadsheet and worksheet.")
            
        # Add headers if this is a new worksheet
        if not self.sheet.row_count:
            self.sheet.append_row(["Name", "Phone", "Address", "Issue", "Preferred Time", "Timestamp"])

    def store_lead(self, session):
        """
        Store the lead information from the session object into Google Sheets.
        """
        lead = session["lead"]
        
        # Append the lead data with timestamp
        self.sheet.append_row([
            lead["name"],
            lead["phone"],
            lead["address"],
            lead["issue"],
            lead["preferred_time"],
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ])