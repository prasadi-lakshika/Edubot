-- MySQL setup script for the chatbot system
-- Run in MySQL client or Workbench

CREATE DATABASE IF NOT EXISTS chatbot_db;
USE chatbot_db;

-- Courses table
CREATE TABLE IF NOT EXISTS courses (
    course_id INT AUTO_INCREMENT PRIMARY KEY,
    course_name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    duration_months INT,
    fee DECIMAL(10,2),
    certification TINYINT(1) DEFAULT 0,
    description TEXT
);

-- Branches table
CREATE TABLE IF NOT EXISTS branches (
    branch_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500),
    contact VARCHAR(100)
);

-- FAQs table
CREATE TABLE IF NOT EXISTS faqs (
    faq_id INT AUTO_INCREMENT PRIMARY KEY,
    question VARCHAR(500) NOT NULL,
    answer TEXT NOT NULL,
    tag VARCHAR(100)
);

-- Sample data (optional)
INSERT INTO courses (course_name, category, duration_months, fee, certification, description)
VALUES 
    ('Mathematics Foundations', 'STEM', 3, 0.00, 1, 'Core concepts: algebra, functions, problem solving'),
    ('Introduction to Programming (Python)', 'Computer Science', 3, 0.00, 1, 'Basics of Python, variables, loops, functions'),
    ('Academic Writing Basics', 'Study Skills', 2, 0.00, 1, 'Essay structure, citations, clarity and style'),
    ('Digital Literacy', 'General', 2, 0.00, 1, 'Email, online safety, documents, and productivity tools');

INSERT INTO branches (name, address, contact)
VALUES 
    ('Main Support', 'Online', 'support@edubot.local'),
    ('Admissions Desk', 'Online', 'admissions@edubot.local'),
    ('Help Center', 'Online', '+00-000-0000');

INSERT INTO faqs (question, answer, tag)
VALUES 
    ('What can you help me with?', 'I can help with course info, study tips, fees, admissions, and general education questions. Try: “What courses do you offer?”', 'faq'),
    ('What courses do you offer?', 'I offer short programs in STEM, Computer Science, and Study Skills. Ask “List of programs” to see what’s available.', 'courses_offered'),
    ('How do I apply?', 'You can apply online. Tell me which course you want and I’ll outline the steps and requirements.', 'admission_process'),
    ('Do you provide certificates?', 'Yes—many programs include a completion certificate. Ask about a specific course to confirm.', 'faq'),
    ('What are the fees?', 'Some programs are free for this demo dataset. Ask “course details” followed by a course name for fee and duration.', 'fees');
