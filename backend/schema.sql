CREATE DATABASE IF NOT EXISTS gram_panchayat CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE gram_panchayat;

CREATE TABLE attendance (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	name VARCHAR(255) NOT NULL, 
	date VARCHAR(255) NOT NULL, 
	in_time VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_attendance_code ON attendance (code);

CREATE TABLE birth_death (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	name VARCHAR(255) NOT NULL, 
	type VARCHAR(255) NOT NULL, 
	date VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_birth_death_code ON birth_death (code);

CREATE TABLE certificates (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	citizen VARCHAR(255) NOT NULL, 
	type VARCHAR(255) NOT NULL, 
	applied_on VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_certificates_code ON certificates (code);

CREATE TABLE citizens (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	name VARCHAR(255) NOT NULL, 
	mobile VARCHAR(255) NOT NULL, 
	ward VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_citizens_code ON citizens (code);

CREATE TABLE complaints (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	citizen VARCHAR(255) NOT NULL, 
	issue VARCHAR(255) NOT NULL, 
	ward VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_complaints_code ON complaints (code);

CREATE TABLE development_projects (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	project VARCHAR(255) NOT NULL, 
	budget INTEGER NOT NULL, 
	location VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_development_projects_code ON development_projects (code);

CREATE TABLE documents (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	document VARCHAR(255) NOT NULL, 
	type VARCHAR(255) NOT NULL, 
	owner VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_documents_code ON documents (code);

CREATE TABLE employees (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	name VARCHAR(255) NOT NULL, 
	post VARCHAR(255) NOT NULL, 
	mobile VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_employees_code ON employees (code);

CREATE TABLE families (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	head VARCHAR(255) NOT NULL, 
	members INTEGER NOT NULL, 
	address VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_families_code ON families (code);

CREATE TABLE gram_sabha (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	agenda VARCHAR(255) NOT NULL, 
	date VARCHAR(255) NOT NULL, 
	attendees INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_gram_sabha_code ON gram_sabha (code);

CREATE TABLE income_expense (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	item VARCHAR(255) NOT NULL, 
	type VARCHAR(255) NOT NULL, 
	amount INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_income_expense_code ON income_expense (code);

CREATE TABLE notifications (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	message VARCHAR(255) NOT NULL, 
	send_to VARCHAR(255) NOT NULL, 
	date VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_notifications_code ON notifications (code);

CREATE TABLE payments (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	payer VARCHAR(255) NOT NULL, 
	paid_for VARCHAR(255) NOT NULL, 
	amount INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_payments_code ON payments (code);

CREATE TABLE properties (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	owner VARCHAR(255) NOT NULL, 
	house_no VARCHAR(255) NOT NULL, 
	area_sqft INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_properties_code ON properties (code);

CREATE TABLE reports (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	report VARCHAR(255) NOT NULL, 
	period VARCHAR(255) NOT NULL, 
	format VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_reports_code ON reports (code);

CREATE TABLE scheme_applications (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	citizen VARCHAR(255) NOT NULL, 
	scheme VARCHAR(255) NOT NULL, 
	applied_on VARCHAR(255) NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_scheme_applications_code ON scheme_applications (code);

CREATE TABLE tax_demands (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	owner VARCHAR(255) NOT NULL, 
	amount INTEGER NOT NULL, 
	pending INTEGER NOT NULL, 
	fin_year VARCHAR(20), 
	due_date DATE, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_tax_demands_code ON tax_demands (code);

CREATE TABLE users (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	username VARCHAR(50) NOT NULL, 
	password_hash VARCHAR(100) NOT NULL, 
	full_name VARCHAR(100) NOT NULL, 
	`role` VARCHAR(30) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (username)
)CHARSET=utf8mb4;

CREATE TABLE water_bills (
	id INTEGER NOT NULL AUTO_INCREMENT, 
	code VARCHAR(20), 
	name VARCHAR(255) NOT NULL, 
	units INTEGER NOT NULL, 
	amount INTEGER NOT NULL, 
	status VARCHAR(30) NOT NULL, 
	created_by INTEGER, 
	created_at DATETIME DEFAULT (now()), 
	PRIMARY KEY (id)
)CHARSET=utf8mb4;
CREATE INDEX ix_water_bills_code ON water_bills (code);
