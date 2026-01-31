CREATE DATABASE tpms_db;
USE tpms_db;
CREATE TABLE user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(120) NOT NULL,
    role VARCHAR(20) NOT NULL
);
CREATE TABLE student (
    usn VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    branch VARCHAR(50) NOT NULL,
    cgpa FLOAT NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    skills TEXT,
    user_id INT,
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);
CREATE TABLE company (
    cid INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(100) NOT NULL,
    package FLOAT NOT NULL,
    criteria TEXT NOT NULL,
    visit_date DATE NOT NULL
);
CREATE TABLE training (
    tid INT AUTO_INCREMENT PRIMARY KEY,
    topic VARCHAR(200) NOT NULL,
    trainer VARCHAR(100) NOT NULL,
    date DATE NOT NULL,
    description TEXT
);
CREATE TABLE placement (
    pid INT AUTO_INCREMENT PRIMARY KEY,
    usn VARCHAR(10) NOT NULL,
    cid INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    application_date DATE NOT NULL DEFAULT '2025-05-06',
    FOREIGN KEY (usn) REFERENCES student(usn) ON DELETE CASCADE,
    FOREIGN KEY (cid) REFERENCES company(cid) ON DELETE CASCADE
);
INSERT INTO user (username, password_hash, role) 
VALUES ('admin', 'pbkdf2:sha256:260000$YOUR_HASHED_PASSWORD', 'admin');
USE tpms_db;
INSERT INTO user (username, password_hash, role) VALUES ('admin', 'pbkdf2:sha256:260000$SpOOhnf2gcwFhGnM$5570e515213c23a1896b335ab4c53e74d8f86f5d5c7c4ea4e1b582328df51771', 'admin');
DELETE FROM user WHERE username='admin';
INSERT INTO student (usn, name, branch, cgpa, email, phone, skills, user_id) VALUES
('1RV21CS001', 'Amit Kumar', 'CSE', 8.5, 'amit.kumar@example.com', '9876543210', 'Python, Java', NULL),
('1RV21CS002', 'Priya Sharma', 'CSE', 9.1, 'priya.sharma@example.com', '9876543211', 'C++, SQL', NULL),
('1RV21EC003', 'Rahul Verma', 'ECE', 7.8, 'rahul.verma@example.com', '9876543212', 'Embedded, VHDL', NULL);
INSERT INTO company (name, role, package, criteria, visit_date) VALUES
('Infosys', 'Software Engineer', 6.5, 'CGPA >= 7.0', '2024-06-15'),
('TCS', 'System Engineer', 5.0, 'CGPA >= 6.5', '2024-06-20'),
('Samsung', 'R&D Engineer', 12.0, 'CGPA >= 8.0', '2024-07-01');
INSERT INTO training (topic, trainer, date, description) VALUES
('Python Bootcamp', 'Dr. Suresh', '2024-05-10', 'Comprehensive Python programming training.'),
('Aptitude Skills', 'Ms. Neha', '2024-05-20', 'Aptitude and logical reasoning for placements.'),
('Embedded Systems', 'Mr. Rajeev', '2024-06-05', 'Hands-on embedded systems workshop.');
INSERT INTO placement (usn, cid, status, application_date) VALUES
('1RV21CS001', 1, 'Selected', '2024-06-16'),
('1RV21CS002', 2, 'Applied', '2024-06-21');
ALTER TABLE company ADD COLUMN username VARCHAR(80) UNIQUE, ADD COLUMN password_hash VARCHAR(120);
CREATE TABLE training_enrollment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usn VARCHAR(10),
    tid INT,
    FOREIGN KEY (usn) REFERENCES student(usn) ON DELETE CASCADE,
    FOREIGN KEY (tid) REFERENCES training(tid) ON DELETE CASCADE
);
SELECT * FROM student;
