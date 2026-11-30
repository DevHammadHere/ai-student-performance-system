# Requirements Summary

Summary of the **official SRS** (`docs/SRS.docx`): functional requirements FR001-FR015 and use cases UC001-UC013. The text is taken directly from the SRS. `SRS.docx` is the authoritative document; if anything here differs, the SRS wins.

## Quick reference

| ID | Requirement | User(s) | Use case |
|---|---|---|---|
| FR001 | Login and Logout | Admin, Teacher, Student | UC001 |
| FR002 | Manage Users | Admin | UC002 |
| FR003 | Manage Students | Admin | UC003 |
| FR004 | Manage Courses and Enrollment | Admin | UC004 |
| FR005 | Record Attendance | Teacher | UC005 |
| FR006 | Enter Assessment Marks | Teacher | UC006 |
| FR007 | Import Data from CSV/Excel | Admin, Teacher | UC007 |
| FR008 | Train and Evaluate ML Model | Admin | UC008 |
| FR009 | Predict Academic Risk Level | Teacher (also run automatically when new attendance or marks are saved) | UC009 |
| FR010 | View Analytics Dashboard | Admin, Teacher, Student | UC010 |
| FR011 | Generate Early Alerts | System (automatic); viewed by Teacher and Student | UC009, UC011 |
| FR012 | Recommend Interventions | Teacher | UC011 |
| FR013 | Record Intervention | Teacher | UC011 |
| FR014 | View Own Performance | Student | UC012 |
| FR015 | Generate Reports | Admin, Teacher | UC013 |

## Functional requirements

### FR001: Login and Logout

- **Purpose:** Users must log in so that the system can identify them and show only the pages and data allowed for their role.
- **User(s):** Admin, Teacher, Student
- **Inputs:**
  - **Email:** Registered email address of the user.
  - **Password:** Account password. Passwords are stored in hashed form, never as plain text.
- **Output:** The user is logged in and redirected to the dashboard for their role. On logout, the session ends and the user returns to the login page.

### FR002: Manage Users

- **Purpose:** The Admin must be able to create and maintain accounts for teachers, students and other admins.
- **User(s):** Admin
- **Inputs:**
  - **Name:** Full name of the user.
  - **Email:** Unique, valid email address used for login.
  - **Role:** Admin, Teacher or Student.
  - **Initial Password:** At least 8 characters, including letters and a number.
  - **Status:** Active or Inactive. Inactive users cannot log in.
- **Output:** The user account is created, updated or deactivated, and the user list is updated.

### FR003: Manage Students

- **Purpose:** The system must store the academic profile of each student so that their data can be analyzed.
- **User(s):** Admin
- **Inputs:**
  - **Roll Number:** Unique university roll number (e.g. F23BINFT1E02203).
  - **Name:** Full name of the student.
  - **Program:** Degree program, e.g. BS Information Technology.
  - **Semester:** Current semester (1 to 8).
  - **Previous GPA/CGPA:** Value between 0.00 and 4.00, if available.
  - **Contact:** Email and phone number.
- **Output:** The student record is added, updated or removed, and students can be searched by name, roll number, program or semester.

### FR004: Manage Courses and Enrollment

- **Purpose:** The system must know which courses exist, which teacher teaches each course and which students are enrolled in it.
- **User(s):** Admin
- **Inputs:**
  - **Course Code and Title:** Unique code and name of the course.
  - **Credit Hours:** Number of credit hours.
  - **Semester:** Semester in which the course is offered.
  - **Teacher:** Teacher assigned to the course.
  - **Students:** Students enrolled in the course.
- **Output:** The course is saved, the teacher is assigned, and the selected students are enrolled in the course.

### FR005: Record Attendance

- **Purpose:** Teachers must be able to record attendance so that attendance percentage can be used in the analysis.
- **User(s):** Teacher
- **Inputs:**
  - **Course:** One of the teacher's assigned courses.
  - **Date:** Date of the class session; cannot be a future date.
  - **Status:** Present or Absent for each enrolled student.
- **Output:** Attendance is saved and each student's attendance percentage for the course is recalculated automatically.

### FR006: Enter Assessment Marks

- **Purpose:** Teachers must be able to enter marks so that student performance can be analyzed and predicted.
- **User(s):** Teacher
- **Inputs:**
  - **Course:** One of the teacher's assigned courses.
  - **Assessment Type:** Quiz, Assignment, Mid-term or Final.
  - **Title and Total Marks:** Name of the assessment and its total marks (greater than 0).
  - **Obtained Marks:** Marks of each student; cannot be negative or greater than the total marks.
- **Output:** Marks are validated and saved, and become available to the analytics and prediction modules.

### FR007: Import Data from CSV/Excel

- **Purpose:** Teachers and the Admin often already keep attendance and marks in spreadsheets; importing them saves time and avoids re-typing.
- **User(s):** Admin, Teacher
- **Inputs:**
  - **File:** A .csv or .xlsx file that follows the downloadable template format.
  - **Data Type:** Students, Attendance or Marks.
  - **Course:** The course the data belongs to (for attendance and marks).
- **Output:** Valid rows are imported into the database, and the system shows a summary of rows imported and rows rejected with the reason for each rejection.

### FR008: Train and Evaluate ML Model

- **Purpose:** A machine-learning model must be trained and evaluated before it can be used for predictions, and retrained when more data is available.
- **User(s):** Admin
- **Inputs:**
  - **Training Dataset:** Historical academic data from the database or an uploaded dataset.
  - **Algorithm:** Logistic Regression, Decision Tree or Random Forest.
  - **Train-Test Split:** Percentage of data used for testing (default 20%).
- **Output:** The model is trained and evaluated, and its accuracy, precision, recall, F1-score and confusion matrix are shown. The Admin can activate the best model for predictions.

### FR009: Predict Academic Risk Level

- **Purpose:** The system must estimate which students are likely to perform poorly so that they can be supported early.
- **User(s):** Teacher (also run automatically when new attendance or marks are saved)
- **Inputs:**
  - **Course:** The course for which predictions are needed.
  - **Student Features:** Taken automatically from the database: attendance percentage, quiz average, assignment average, mid-term marks, previous GPA and number of missed assessments.
- **Output:** Each student receives a risk level (Low, Medium or High) with a confidence score and the main contributing factors. Students without enough data are shown as "Not enough data".

### FR010: View Analytics Dashboard

- **Purpose:** Users need a visual summary of academic performance so they can understand trends quickly.
- **User(s):** Admin, Teacher, Student
- **Inputs:**
  - **Filters:** Course, semester and date range (optional).
- **Output:** Charts of attendance trends, marks distribution and risk-level distribution are shown. Teachers see only their own courses, students see only their own data, and the Admin sees department-wide data.

### FR011: Generate Early Alerts

- **Purpose:** Teachers and students must be informed early when a student is at risk.
- **User(s):** System (automatic); viewed by Teacher and Student
- **Inputs:**
  - **Risk Prediction:** A High risk level from FR009.
  - **Attendance Threshold:** Configurable minimum attendance percentage (default 75%).
- **Output:** An alert is created for the student and the course teacher when the student's risk level is High or attendance falls below the threshold.

### FR012: Recommend Interventions

- **Purpose:** Teachers need guidance on what support action fits each at-risk student.
- **User(s):** Teacher
- **Inputs:**
  - **Risk Factors:** The main factors of the student's prediction, e.g. low attendance or low quiz marks.
- **Output:** Suggested actions are shown, for example: attendance warning for low attendance, extra classes or tutoring for low marks, and counseling for high overall risk.

### FR013: Record Intervention

- **Purpose:** Interventions must be recorded so that the department can follow up on each at-risk student.
- **User(s):** Teacher
- **Inputs:**
  - **Alert:** The alert being handled.
  - **Action Taken:** e.g. counseling session, extra class, warning issued.
  - **Date and Notes:** Date of the action and any remarks.
  - **Outcome:** Pending, Improved or No Improvement.
- **Output:** The intervention is saved in the student's history, and the alert status is updated (Open, In Progress or Resolved).

### FR014: View Own Performance

- **Purpose:** Students should be able to see their own progress and recommendations so that they can improve.
- **User(s):** Student
- **Inputs:**
  - **Course:** One of the student's enrolled courses (optional filter).
- **Output:** The student sees their attendance percentage, marks, risk level, alerts and recommendations for each enrolled course.

### FR015: Generate Reports

- **Purpose:** Teachers and the Admin need reports of at-risk students for meetings and record keeping.
- **User(s):** Admin, Teacher
- **Inputs:**
  - **Report Type:** At-risk students, course performance summary or intervention summary.
  - **Course and Semester:** Filters for the report.
  - **Format:** PDF or CSV.
- **Output:** The report is generated and can be viewed or downloaded in the selected format.

## Use cases

| ID | Name | Actor(s) | Requirement(s) |
|---|---|---|---|
| UC001 | Login and Logout | Admin, Teacher, Student | FR001 |
| UC002 | Manage Users | Admin | FR002 |
| UC003 | Manage Students | Admin | FR003 |
| UC004 | Manage Courses and Enrollment | Admin | FR004 |
| UC005 | Record Attendance | Teacher | FR005 |
| UC006 | Enter Marks | Teacher | FR006 |
| UC007 | Import Data from CSV/Excel | Admin, Teacher | FR007 |
| UC008 | Train and Evaluate ML Model | Admin | FR008 |
| UC009 | Predict Risk Level | Teacher (and System) | FR009, FR011 |
| UC010 | View Analytics Dashboard | Admin, Teacher, Student | FR010 |
| UC011 | View Alerts and Record Intervention | Teacher | FR011, FR012, FR013 |
| UC012 | View Own Performance | Student | FR014 |
| UC013 | Generate Reports | Admin, Teacher | FR015 |
