import os
from datetime import datetime
import joblib
import pandas as pd
import streamlit as st
import mysql.connector

st.set_page_config(page_title='Transaction Risk Monitor', layout='centered')
st.title('Financial Transaction Risk Monitor')
st.caption('Educational prototype — synthetic training labels; not a production fraud detector.')
artifact = joblib.load('risk_model.joblib')
model = artifact['model']
with st.form('transaction'):
    txn_id = st.text_input('Transaction ID', value='TXN001')
    amount = st.number_input('Amount (INR)', min_value=0.0, value=12000.0)
    hour = st.slider('Hour of transaction', 0, 23, 14)
    changed = st.checkbox('Location changed')
    count = st.number_input('Transactions in last 24 hours', min_value=0, value=3)
    submitted = st.form_submit_button('Assess risk')
if submitted:
    x = pd.DataFrame([{'amount': amount, 'hour_of_day': hour,
                       'location_changed': int(changed),
                       'transactions_last_24h': count}])[artifact['features']]
    probability = float(model.predict_proba(x)[0, 1])
    level = 'High' if probability >= 0.7 else ('Medium' if probability >= 0.3 else 'Low')
    st.metric('Model score (synthetic-policy likelihood)', f'{probability:.1%}')
    st.write(f'**Review priority:** {level}')
    st.info('This score is not a calibrated probability of actual fraud.')
    try:
        conn = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'risk_monitoring'))
        cur = conn.cursor()
        cur.execute('''INSERT INTO risk_assessments
          (transaction_id, amount, hour_of_day, location_changed,
           transactions_last_24h, risk_probability, risk_level, model_version)
          VALUES (%s,%s,%s,%s,%s,%s,%s,%s)''',
          (txn_id, amount, hour, int(changed), count, probability,
           level, artifact['version']))
        conn.commit()
        st.success('Assessment saved to MySQL audit table.')
    except mysql.connector.Error as e:
        st.error(f'MySQL save failed: {e}')
    finally:
        if 'cur' in locals(): cur.close()
        if 'conn' in locals() and conn.is_connected(): conn.close()

st.subheader('Compliance review report')
if st.button('Load stored assessments'):
    try:
        conn = mysql.connector.connect(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', ''),
            database=os.getenv('MYSQL_DATABASE', 'risk_monitoring'))
        cur = conn.cursor(dictionary=True)
        cur.execute('SELECT * FROM risk_assessments ORDER BY assessed_at DESC LIMIT 500')
        rows = cur.fetchall()
        report = pd.DataFrame(rows)
        st.dataframe(report, use_container_width=True)
        if not report.empty:
            st.download_button('Download CSV report',
                               report.to_csv(index=False).encode('utf-8'),
                               file_name='risk_assessments.csv', mime='text/csv')
    except mysql.connector.Error as e:
        st.error(f'Could not load report: {e}')
    finally:
        if 'cur' in locals(): cur.close()
        if 'conn' in locals() and conn.is_connected(): conn.close()
