from flask import Flask, render_template, request
import pandas as pd
from datetime import datetime, timedelta

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    cre_stage_counts = {}
    dates = []
    date_counts = {}
    total_cre = 0
    total_date = 0
    stage_totals = {}

    if request.method == 'POST':
        # Get the uploaded file
        file = request.files['csvFile']
        if file:
            # Read CSV into pandas DataFrame
            df = pd.read_csv(file)
            
            # Clean data (handle missing values and trim spaces)
            df['AssignedTo'] = df['AssignedTo'].fillna('').str.strip()
            df['Stage'] = df['Stage'].fillna('').str.strip()
            df['Generatedon'] = df['Generatedon'].fillna('').str.strip()
            df['AttendingRM'] = df['AttendingRM'].fillna('').str.strip()

            # Define CREs and stages
            cres = ['Nikita Davey', 'SNAZZY WEALTH PVT LTD', 'Jay Makwana', 'Karthegeyan P', 'Syed Arfath']
            stages = ['New Lead', 'Lead Followup', 'Yet To Talk', 'Lead Lost', 'Lead Cold', 'Lead Won', 'Lead Hot', 'Lead Warm', 'Lead Topup']

            # Parse dates and filter based on form input
            from_date = datetime.strptime(request.form['fromDate'], '%Y-%m-%d')
            to_date = datetime.strptime(request.form['toDate'], '%Y-%m-%d')
            
            # Convert Generatedon to datetime, assuming DD-MM-YYYY format
            df['Generatedon'] = pd.to_datetime(df['Generatedon'], format='%d-%m-%Y', errors='coerce')
            df = df.dropna(subset=['Generatedon'])  # Drop rows with invalid dates
            df = df[(df['Generatedon'] >= from_date) & (df['Generatedon'] <= to_date)]

            # CRE-wise stage counts
            for cre in cres:
                cre_stage_counts[cre] = {stage: 0 for stage in stages}
            for _, row in df.iterrows():
                assigned_cre = row['AssignedTo'] if row['AssignedTo'] in cres else None
                attending_cre = row['AttendingRM'] if row['AttendingRM'] in cres else None
                effective_cre = attending_cre or assigned_cre
                if effective_cre and row['Stage'] in stages:
                    cre_stage_counts[effective_cre][row['Stage']] += 1
            total_cre = sum(sum(counts.values()) for counts in cre_stage_counts.values())

            # Calculate stage totals across all CREs
            stage_totals = {stage: sum(cre_stage_counts[cre][stage] for cre in cres) for stage in stages}

            # Date-wise B2B totals
            current_date = from_date
            while current_date <= to_date:
                date_str = current_date.strftime('%d/%m/%Y')
                dates.append(date_str)
                # Optimized single mask to avoid warning
                mask = ((df['AssignedTo'].isin(cres)) | (df['AttendingRM'].isin(cres))) & (df['Generatedon'].dt.date == current_date.date())
                date_counts[date_str] = len(df[mask])
                current_date += timedelta(days=1)
            total_date = sum(date_counts.values())

            return render_template('index.html', 
                                  cre_stage_counts=cre_stage_counts, 
                                  stages=stages, 
                                  cres=cres, 
                                  total_cre=total_cre,
                                  dates=dates, 
                                  date_counts=date_counts, 
                                  total_date=total_date,
                                  from_date=from_date.strftime('%d/%m/%Y'),
                                  to_date=to_date.strftime('%d/%m/%Y'),
                                  stage_totals=stage_totals)

    return render_template('index.html', 
                          cre_stage_counts={}, 
                          stages=[], 
                          cres=[], 
                          total_cre=0,
                          dates=[], 
                          date_counts={}, 
                          total_date=0,
                          from_date='', 
                          to_date='',
                          stage_totals={})

if __name__ == '__main__':
    app.run(debug=True)