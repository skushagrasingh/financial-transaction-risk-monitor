CREATE DATABASE IF NOT EXISTS risk_monitoring;
USE risk_monitoring;
CREATE TABLE IF NOT EXISTS risk_assessments (
 id INT AUTO_INCREMENT PRIMARY KEY,
 transaction_id VARCHAR(40) NOT NULL,
 amount DECIMAL(12,2) NOT NULL,
 hour_of_day INT NOT NULL,
 location_changed TINYINT NOT NULL,
 transactions_last_24h INT NOT NULL,
 risk_probability DECIMAL(6,5) NOT NULL,
 risk_level VARCHAR(10) NOT NULL,
 model_version VARCHAR(30) NOT NULL,
 assessed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 INDEX idx_risk_level (risk_level)
);
