# Intelligent Financial Assistant (IFA)

## 1. Project overview

The Intelligent Financial Assistant is a Python desktop application that helps an individual record income and expenditure, understand spending behaviour, estimate future expenditure and receive saving suggestions.

It addresses Question 5: **AI-Powered Personal Finance Management Agent**.

### Implemented assignment requirements

1. Enter income, including source, amount and date.
2. Record daily expenditure, including description, amount and date.
3. Automatically categorise expenses using a rule-based classification engine.
4. Analyse spending patterns by grouping expenditure by category.
5. Flag categories that account for at least 35% of current-month expenditure.
6. Predict next-month expenditure using the average of up to the latest three recorded months.
7. Generate saving recommendations based on income, balance and spending categories.
8. Generate a financial summary and export transaction records to CSV.

## 2. Technologies

- Python 3.10 or newer recommended
- Tkinter (desktop graphical interface; normally included with Python)
- SQLite (built into Python)
- Pandas (data analysis)
- Matplotlib (charts)
- Visual Studio Code (development environment)

## 3. Project structure

```text
Intelligent_Financial_Assistant/
│
├── finance_agent.py       # Main application and AI logic
├── requirements.txt       # External Python dependencies
├── README.md              # This implementation guide
├── run_windows.bat        # Optional Windows launch script
├── demo_transactions.csv  # Suggested demonstration data
└── .gitignore             # Excludes generated files
```

The SQLite database `finance_data.db` is created automatically the first time the application runs. Do not delete it if you want to retain saved transactions.

## 4. Installation and implementation procedure (Windows + VS Code)

### Step 1: Install Python

1. Download Python 3 from https://www.python.org/downloads/
2. Run the installer.
3. On the first installer screen, tick **Add Python to PATH**.
4. Complete installation.
5. Open Command Prompt or the VS Code terminal and run:

```powershell
python --version
```

If `python` is not recognised, try:

```powershell
py --version
```

If neither command works, reopen VS Code after installing Python. If needed, rerun the Python installer and enable the PATH option.

### Step 2: Open the project in VS Code

1. Extract the ZIP file to a convenient location, such as Documents.
2. Open VS Code.
3. Select **File → Open Folder**.
4. Select the extracted `Intelligent_Financial_Assistant` folder.
5. In the Explorer panel, confirm that `finance_agent.py` and `requirements.txt` are visible.

### Step 3: Select the Python interpreter

1. In VS Code, press `Ctrl + Shift + P`.
2. Search for **Python: Select Interpreter**.
3. Select your installed Python version.
4. If prompted, install Microsoft's Python extension.

### Step 4: Open the integrated terminal

Select **Terminal → New Terminal**. Confirm that the terminal is in the project folder. The terminal path should end with:

```text
Intelligent_Financial_Assistant
```

### Step 5: Create a virtual environment

In PowerShell, run:

```powershell
python -m venv venv
```

If the `python` command is unavailable but `py` works:

```powershell
py -m venv venv
```

### Step 6: Activate the virtual environment

For a PowerShell terminal:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use this command for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\venv\Scripts\Activate.ps1
```

Alternatively, change the VS Code terminal profile to Command Prompt and run:

```cmd
venv\Scripts\activate.bat
```

When activation succeeds, `(venv)` should appear at the start of the terminal prompt. Run the following commands in that same terminal.

### Step 7: Install project dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

SQLite and Tkinter are part of the standard Python distribution on most Windows installations. If Tkinter is unavailable, reinstall Python using the official Windows installer and include the Tcl/Tk component.

### Step 8: Run the application

```powershell
python finance_agent.py
```

A desktop window titled **Intelligent Financial Assistant** should open.

### Step 9: Verify database creation

After the first launch, a file named `finance_data.db` should appear in the project folder. This file stores income and expense records. The application creates its tables automatically.

### Step 10: Close and reopen the application

Close the application window, then run:

```powershell
python finance_agent.py
```

Your previously saved transactions should still be available. This verifies persistent storage.

## 5. Demonstration procedure for the lecturer

Use the following demonstration sequence.

### Demonstration A: Add income

Open **Add Income** and enter:

| Field | Demonstration value |
|---|---|
| Income source | HELB |
| Amount | 20000 |
| Date | 2026-09-01 |

Save it. Add another record:

| Field | Demonstration value |
|---|---|
| Income source | Allowance |
| Amount | 10000 |
| Date | 2026-09-01 |

Total recorded income should be KSh 30,000.

### Demonstration B: Add expenses and show automatic classification

Open **Add Expense** and add these records:

| Description | Amount (KSh) | Expected category |
|---|---:|---|
| Matatu fare | 500 | Transport |
| Groceries | 2000 | Food |
| Spotify subscription | 300 | Entertainment |
| Printing notes | 400 | Education |
| Safaricom data | 500 | Communication |
| Hospital medicine | 800 | Health |
| New clothes | 2500 | Shopping |

The category is assigned automatically. Explain that the classifier checks the description against category keywords. An unmatched description is assigned to `Other`.

### Demonstration C: Show the dashboard

Open **Dashboard**. Explain the income, expenditure, balance, savings rate and expenditure-by-category chart.

### Demonstration D: Show records

Open **Records** to show that income and expenses are saved in the SQLite database. Use **Export Records to CSV** to demonstrate report-data export.

### Demonstration E: Show intelligent analysis

Open **AI Insights** and click **Generate / Refresh Report**. Explain each section:

- Financial summary: totals income, expenditure, balance and recorded savings rate.
- Spending pattern analysis: groups expenses by category and calculates category shares.
- Excessive spending check: identifies a category representing 35% or more of current-month expenditure.
- Future expenditure forecast: averages the latest three available monthly expenditure totals (or fewer if less history exists).
- Saving recommendations: responds to the user's recorded balance and category spending.

### Demonstration F: Demonstrate prediction with multiple months

For a clear forecast, add expenses dated in three different months:

| Month | Example total expenditure |
|---|---:|
| September 2026 | KSh 8,000 |
| October 2026 | KSh 10,000 |
| November 2026 | KSh 12,000 |

The predicted amount is:

```text
(8,000 + 10,000 + 12,000) / 3 = KSh 10,000
```

The prediction is a simple historical-average baseline, not a trained machine-learning model. Explain this limitation honestly.

**Important:** The excessive-spending alert checks the current calendar month. For a demonstration outside November 2026, enter some sample expense records using the current month date if you want to trigger that alert.

## 6. How the intelligent agent works

### A. Expense categorisation

The application uses a rule-based classifier. For example, a description containing `matatu`, `bus` or `fare` is classified as Transport. A description containing `printing`, `books` or `tuition` is classified as Education.

### B. Spending pattern recognition

Pandas groups all saved expenses by category, totals each category and calculates its percentage of overall recorded expenditure.

### C. Excessive spending detection

The system groups current-month expenses by category. It flags a category if it accounts for 35% or more of current-month expenditure. This is a configurable concentration threshold, not a universal definition of excessive spending.

### D. Predictive analysis

The system groups expenses by calendar month and calculates the average of the latest three available monthly totals. That average is used as a baseline estimate for the next month.

### E. Personalised recommendations

Recommendations depend on the user's recorded income, expenditure, balance, food spending and discretionary spending (Entertainment and Shopping). The system suggests a savings target and practical spending adjustments.

## 7. Testing checklist

| Test | Action | Expected result |
|---|---|---|
| Income entry | Enter a valid income | Success message and record appears |
| Invalid income | Enter a negative or non-numeric amount | Validation error |
| Expense entry | Enter `Matatu fare` | Category is Transport |
| Unknown expense | Enter an unmatched description | Category is Other |
| Invalid date | Enter a date not in YYYY-MM-DD format | Validation error |
| Dashboard | Add income and expenses | Totals and chart update |
| Persistence | Close and reopen application | Previous records remain |
| Forecast | Add records in several months | Average-based prediction appears |
| Report | Generate AI Insights | Summary and recommendations appear |
| CSV export | Export records | A CSV file is created at selected location |

## 8. Design and development report outline

Use this outline when writing your project report:

1. **Introduction:** Explain the personal finance management problem.
2. **Problem statement:** Manual expense tracking makes it difficult to understand spending patterns and plan savings.
3. **Objectives:** List the eight objectives from the assignment.
4. **Requirements analysis:** Describe functional and non-functional requirements.
5. **System design:** Include the architecture, database tables and application workflow.
6. **Implementation:** Explain Python, Tkinter, SQLite, Pandas and Matplotlib.
7. **Intelligent techniques:** Explain rule-based categorisation, pattern recognition, threshold alerts, average forecasting and personalised recommendations.
8. **Testing:** Include the test checklist and actual screenshots/results.
9. **Limitations:** Explain that keyword classification can misclassify ambiguous descriptions and the forecast needs sufficient historical data.
10. **Conclusion and future improvements:** Discuss possible improvements such as machine-learning classification, stronger time-series forecasting, user authentication, budgets and PDF reports.

## 9. Important academic note

This implementation is a **rule-based intelligent agent with statistical forecasting**. It demonstrates the requested intelligent functions without requiring an online AI service or paid API. Do not describe the current version as a trained machine-learning system. If your lecturer specifically requires machine learning, extend the project with a trained model and explain its training data, features and evaluation.

Use fictional or sample financial data during demonstrations. The application is an educational budgeting tool, not professional financial advice.
