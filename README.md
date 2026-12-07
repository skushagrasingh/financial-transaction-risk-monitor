# Financial Transaction Risk Monitor

A beginner-friendly Python, MySQL and Streamlit demonstration project for risk and compliance interviews.

## Setup (Windows PowerShell)
1. Install Python 3.10+ and MySQL Server. Start MySQL.
2. Open this folder in VS Code.
3. Run `py -m venv .venv` then `.\.venv\Scripts\Activate.ps1`.
4. Run `pip install -r requirements.txt`.
5. Run `mysql -u root -p < schema.sql` in a terminal where the MySQL CLI is available; or open `schema.sql` in MySQL Workbench and execute it.
6. Set the connection password in PowerShell: `$env:MYSQL_PASSWORD="YOUR_MYSQL_PASSWORD"` (do not commit passwords).
7. Run `python train_model.py`.
8. Run `streamlit run app.py` and open the local URL shown.
9. Enter transaction details, click **Assess risk**, and then **Load stored assessments** to export CSV.

## Responsible interpretation
The classifier learns synthetic rule-generated labels, not genuine fraud cases. The displayed score estimates similarity to those simulated labels, **not real-world fraud probability**. Holdout metrics are synthetic and should never be presented as verified operational performance. Risk thresholds (0.3/0.7) are illustrative, not validated. The project supports human review; it must not be used for automated financial decisions.

## Example SQL review
```sql
USE risk_monitoring;
SELECT risk_level, COUNT(*) AS total
FROM risk_assessments GROUP BY risk_level;
SELECT transaction_id, amount, risk_probability, assessed_at
FROM risk_assessments WHERE risk_level = 'High'
ORDER BY assessed_at DESC;
```

## Suggested extensions
Use independently labelled public transaction data; assess precision, recall, PR-AUC, calibration, fairness, data drift and access controls. Add reviewer outcomes and model monitoring.
