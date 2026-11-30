# Software Requirements Specification (SRS)

## AI-Powered Student Academic Performance Analysis and Early Intervention System

| | |
|---|---|
| **University** | The Islamia University of Bahawalpur |
| **Degree Program** | BS Information Technology (Final Year Project) |
| **Student** | Hammad Nawaz |
| **Roll No.** | F23BINFT1E02203 |
| **Supervisor** | Dr. Muhammad Asad Ullah |
| **Document Version** | 1.0 |
| **Date** | 30 November 2026 |

---

## Table of Contents

1. Introduction
2. Overall Description
3. Functional Requirements
4. Use Case Model
5. Non-Functional Requirements
6. External Interface Requirements
7. Data Requirements
8. Machine Learning Requirements
9. Ethical and Privacy Considerations
10. Appendix

---

## 1. Introduction

### 1.1 Purpose

This document specifies the software requirements for the **AI-Powered Student Academic Performance Analysis and Early Intervention System**. It describes what the system will do, who will use it, and the constraints under which it will be developed. It is intended for the project supervisor, the FYP evaluation committee, and the developer as a reference throughout design, development, and testing.

### 1.2 Problem Statement

Academic information such as attendance, quiz marks, assignment marks, and exam results is usually stored in separate registers or spreadsheets. Teachers find it difficult to analyze this data consistently, and students who are falling behind are often identified only after final results, when it is too late to help them. There is a need for a system that brings this data together, analyzes it automatically, and flags at-risk students early in the semester.

### 1.3 Scope

The system is a web-based application that will:

- Store and manage student records, courses, attendance, and assessment marks.
- Use a machine-learning model to estimate each student's academic risk level (Low, Medium, High).
- Display performance analytics on a dashboard using charts.
- Generate early alerts for at-risk students and suggest appropriate academic support actions.

The system is a **decision-support tool**. It does not make final academic decisions; teachers and advisors review all predictions before acting on them.

**Out of scope:** online fee management, timetable generation, integration with the university's official ERP/LMS, and mobile applications.

### 1.4 Definitions and Abbreviations

| Term | Meaning |
|---|---|
| SRS | Software Requirements Specification |
| ML | Machine Learning |
| At-risk student | A student predicted to be likely to perform poorly or fail |
| Risk level | The model's output category: Low, Medium, or High |
| Intervention | An action taken to support a student (e.g., counseling, extra classes) |
| CRUD | Create, Read, Update, Delete |
| GPA / CGPA | Grade Point Average / Cumulative Grade Point Average |
| Flask | A Python web framework used for the backend |
| RBAC | Role-Based Access Control |

### 1.5 References

- IEEE Std 830-1998, *IEEE Recommended Practice for Software Requirements Specifications*.
- Cortez, P. and Silva, A. (2008). *Using Data Mining to Predict Secondary School Student Performance*. UCI Machine Learning Repository (Student Performance dataset).
- Flask documentation: https://flask.palletsprojects.com
- Scikit-learn documentation: https://scikit-learn.org

### 1.6 Document Overview

Section 2 gives an overall description of the product and its users. Section 3 lists the functional requirements. Section 4 presents the use case model. Sections 5 to 9 cover non-functional, interface, data, machine learning, and ethical requirements.

---

## 2. Overall Description

### 2.1 Product Perspective

The system is a new, standalone web application. It follows a three-tier architecture:

```mermaid
flowchart LR
    A["Presentation Layer<br/>HTML, CSS, JavaScript,<br/>Bootstrap, Chart.js"] --> B["Application Layer<br/>Python Flask"]
    B --> C["Data Layer<br/>MySQL Database"]
    B --> D["ML Module<br/>Pandas, Scikit-learn"]
    D --> C
```

### 2.2 Product Functions (Summary)

1. User authentication and role-based access.
2. Student, course, and teacher record management.
3. Attendance and assessment marks management.
4. Data import from CSV/Excel files.
5. Machine-learning-based academic risk prediction.
6. Performance analytics dashboard with charts.
7. Early alerts for at-risk students.
8. Intervention recommendations and tracking.
9. Report generation.

### 2.3 User Classes and Characteristics

| User | Description | Main Activities |
|---|---|---|
| **Administrator** | Department/IT staff who manage the system | Manage users, courses, and students; train/retrain the ML model; view all analytics |
| **Teacher** | Course instructors | Enter attendance and marks; view class analytics; view at-risk students; record interventions |
| **Student** | Enrolled students | View own attendance, marks, risk level, and recommendations |

### 2.4 Operating Environment

- **Server:** Any machine running Python 3.10+, Flask, and MySQL 8.0.
- **Client:** Modern web browser (Google Chrome, Microsoft Edge, Mozilla Firefox) on desktop or mobile.
- **Development:** Windows, Visual Studio Code, Git and GitHub.

### 2.5 Design and Implementation Constraints

- Backend must be developed in Python using Flask.
- Data must be stored in a MySQL relational database.
- ML must be implemented with Pandas and Scikit-learn.
- The project must be completed within the two-semester FYP timeline.
- Real student data may be limited; a public dataset and/or synthetic data will be used for model training and testing.

### 2.6 Assumptions and Dependencies

- Teachers will enter attendance and marks regularly and accurately.
- A suitable dataset is available to train an initial model.
- Users have internet/LAN access and a web browser.
- Predictions depend on data quality; incomplete data reduces accuracy.

---

## 3. Functional Requirements

Each requirement has an ID for traceability. Priority: **H** = High, **M** = Medium, **L** = Low.

### 3.1 Authentication and User Management

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The system shall allow users to log in using email and password. | H |
| FR-02 | The system shall store passwords in hashed form (never as plain text). | H |
| FR-03 | The system shall restrict pages and actions based on user role (Admin, Teacher, Student). | H |
| FR-04 | The system shall allow users to log out. | H |
| FR-05 | The Admin shall be able to create, view, update, and deactivate user accounts. | H |
| FR-06 | Users shall be able to change their password. | M |

### 3.2 Student and Course Management

| ID | Requirement | Priority |
|---|---|---|
| FR-07 | The Admin shall be able to add, view, update, and delete student records (name, roll number, program, semester, contact). | H |
| FR-08 | The Admin shall be able to add, view, update, and delete courses. | H |
| FR-09 | The Admin shall be able to assign teachers to courses and enroll students in courses. | H |
| FR-10 | The system shall allow searching and filtering students by name, roll number, program, or semester. | M |

### 3.3 Attendance and Assessment Management

| ID | Requirement | Priority |
|---|---|---|
| FR-11 | Teachers shall be able to record attendance for each class session. | H |
| FR-12 | Teachers shall be able to enter marks for quizzes, assignments, mid-term, and final exams. | H |
| FR-13 | The system shall calculate each student's attendance percentage per course automatically. | H |
| FR-14 | The system shall validate entered marks (e.g., marks cannot exceed total marks or be negative). | H |
| FR-15 | Teachers/Admin shall be able to import attendance and marks from a CSV/Excel file. | M |

### 3.4 Academic Risk Prediction (Machine Learning)

| ID | Requirement | Priority |
|---|---|---|
| FR-16 | The system shall predict a risk level (Low, Medium, High) for each student in each course using a trained ML model. | H |
| FR-17 | Predictions shall use features such as attendance percentage, quiz average, assignment average, mid-term marks, and previous GPA. | H |
| FR-18 | The system shall show the main factors contributing to a student's risk (e.g., "low attendance"). | M |
| FR-19 | The Admin shall be able to retrain the model using updated data. | M |
| FR-20 | The system shall display the model's evaluation metrics (accuracy, precision, recall, F1-score) to the Admin. | M |

### 3.5 Analytics Dashboard

| ID | Requirement | Priority |
|---|---|---|
| FR-21 | The system shall display a dashboard with charts of attendance trends, marks distribution, and risk-level distribution. | H |
| FR-22 | Teachers shall see analytics for their own courses only. | H |
| FR-23 | Students shall see a personal dashboard with their own attendance, marks, and risk level. | H |
| FR-24 | The Admin shall see department-wide analytics. | M |

### 3.6 Early Alerts and Interventions

| ID | Requirement | Priority |
|---|---|---|
| FR-25 | The system shall generate an alert when a student's predicted risk level is High. | H |
| FR-26 | The system shall generate an alert when a student's attendance falls below a configurable threshold (default 75%). | H |
| FR-27 | The system shall suggest intervention actions based on the risk factors (e.g., counseling, extra classes, attendance warning). | M |
| FR-28 | Teachers shall be able to record an intervention taken and its outcome for a student. | M |
| FR-29 | Students shall be able to view alerts and recommendations addressed to them. | M |

### 3.7 Reports

| ID | Requirement | Priority |
|---|---|---|
| FR-30 | The system shall generate a list of at-risk students per course. | H |
| FR-31 | The system shall allow exporting reports to PDF or CSV. | L |

---

## 4. Use Case Model

### 4.1 Use Case Diagram

```mermaid
flowchart LR
    Admin((Admin))
    Teacher((Teacher))
    Student((Student))

    subgraph System["Student Performance Analysis System"]
        UC1([Login / Logout])
        UC2([Manage Users])
        UC3([Manage Students and Courses])
        UC4([Train / Retrain ML Model])
        UC5([Record Attendance])
        UC6([Enter Marks])
        UC7([Import Data from CSV])
        UC8([Predict Risk Level])
        UC9([View Analytics Dashboard])
        UC10([View At-Risk Students and Alerts])
        UC11([Record Intervention])
        UC12([View Own Performance and Recommendations])
        UC13([Generate Reports])
    end

    Admin --- UC1
    Admin --- UC2
    Admin --- UC3
    Admin --- UC4
    Admin --- UC7
    Admin --- UC9
    Admin --- UC13

    Teacher --- UC1
    Teacher --- UC5
    Teacher --- UC6
    Teacher --- UC7
    Teacher --- UC8
    Teacher --- UC9
    Teacher --- UC10
    Teacher --- UC11
    Teacher --- UC13

    Student --- UC1
    Student --- UC12
```

### 4.2 Use Case Descriptions

#### UC-01: Login

| Field | Description |
|---|---|
| **Actors** | Admin, Teacher, Student |
| **Precondition** | User has an active account. |
| **Main Flow** | 1. User opens the login page. 2. User enters email and password. 3. System verifies the credentials. 4. System redirects the user to the dashboard for their role. |
| **Alternate Flow** | 3a. Credentials are invalid: the system shows an error message and the user stays on the login page. |
| **Postcondition** | User is logged in with access limited to their role. |

#### UC-05: Record Attendance

| Field | Description |
|---|---|
| **Actor** | Teacher |
| **Precondition** | Teacher is logged in and assigned to the course. |
| **Main Flow** | 1. Teacher selects a course and date. 2. System lists enrolled students. 3. Teacher marks each student Present or Absent. 4. Teacher clicks Save. 5. System stores the records and updates attendance percentages. |
| **Alternate Flow** | 4a. Attendance for that date already exists: the system asks whether to update it. |
| **Postcondition** | Attendance is saved and attendance percentage is recalculated. |

#### UC-06: Enter Marks

| Field | Description |
|---|---|
| **Actor** | Teacher |
| **Precondition** | Teacher is logged in and assigned to the course. |
| **Main Flow** | 1. Teacher selects a course and assessment type (quiz, assignment, mid-term, final). 2. Teacher enters total marks and obtained marks for each student. 3. System validates the marks. 4. System saves the marks. |
| **Alternate Flow** | 3a. Marks are invalid (negative or above total): the system highlights the error and does not save. |
| **Postcondition** | Marks are stored and available for analysis and prediction. |

#### UC-08: Predict Risk Level

| Field | Description |
|---|---|
| **Actor** | Teacher (also triggered automatically when new data is saved) |
| **Precondition** | A trained model exists and the student has attendance and marks data. |
| **Main Flow** | 1. Teacher opens the course analytics page. 2. System collects each student's features. 3. ML model predicts a risk level for each student. 4. System displays the risk level and main contributing factors. 5. System generates alerts for High-risk students. |
| **Alternate Flow** | 2a. A student has insufficient data: the system shows "Not enough data" instead of a prediction. |
| **Postcondition** | Risk levels are stored and shown; alerts are created where needed. |

#### UC-11: Record Intervention

| Field | Description |
|---|---|
| **Actor** | Teacher |
| **Precondition** | Student has an active alert. |
| **Main Flow** | 1. Teacher opens the at-risk student list. 2. Teacher selects a student and views suggested actions. 3. Teacher records the action taken, date, and notes. 4. System saves the intervention. |
| **Postcondition** | Intervention is recorded and visible in the student's history. |

#### UC-12: View Own Performance

| Field | Description |
|---|---|
| **Actor** | Student |
| **Precondition** | Student is logged in. |
| **Main Flow** | 1. Student opens their dashboard. 2. System shows attendance, marks, risk level, alerts, and recommendations for each enrolled course. |
| **Postcondition** | None (read-only). |

---

## 5. Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | Pages shall load within 3 seconds under normal load (up to 100 concurrent users). |
| NFR-02 | Performance | Risk prediction for one class (up to 60 students) shall complete within 5 seconds. |
| NFR-03 | Security | Passwords shall be hashed using a secure algorithm (e.g., Werkzeug/bcrypt). |
| NFR-04 | Security | The system shall use role-based access control so users can only access permitted data. |
| NFR-05 | Security | The system shall protect against SQL injection by using parameterized queries/ORM. |
| NFR-06 | Security | Sessions shall expire after a period of inactivity. |
| NFR-07 | Usability | The interface shall be simple and usable by teachers with basic computer skills. |
| NFR-08 | Usability | The interface shall be responsive and work on desktop and mobile browsers. |
| NFR-09 | Reliability | The database shall be backed up regularly to prevent data loss. |
| NFR-10 | Maintainability | Code shall follow a modular structure (separate routes, models, templates, and ML module) with comments and version control on GitHub. |
| NFR-11 | Accuracy | The ML model shall be evaluated on test data, and its metrics shall be reported honestly; the target is at least 80% accuracy on the chosen dataset. |
| NFR-12 | Privacy | Student data shall only be visible to authorized users. |

---

## 6. External Interface Requirements

### 6.1 User Interfaces

The main screens planned are:

1. Login page
2. Admin dashboard (users, students, courses, model management)
3. Teacher dashboard (courses, attendance entry, marks entry, analytics, at-risk list)
4. Student dashboard (own performance, alerts, recommendations)
5. Reports page

All screens will use Bootstrap for a consistent, responsive layout and Chart.js for charts.

### 6.2 Software Interfaces

| Component | Technology |
|---|---|
| Backend framework | Python Flask |
| Database | MySQL 8.0 |
| ML libraries | Pandas, NumPy, Scikit-learn |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js |
| Version control | Git and GitHub |

### 6.3 Hardware Interfaces

No special hardware is required. The system runs on a standard computer or server.

### 6.4 Communication Interfaces

The system communicates over HTTP/HTTPS between the browser and the Flask server.

---

## 7. Data Requirements

### 7.1 Main Data Entities

| Entity | Key Attributes |
|---|---|
| **User** | user_id, name, email, password_hash, role, is_active |
| **Student** | student_id, user_id, roll_no, program, semester, previous_gpa |
| **Teacher** | teacher_id, user_id, department, designation |
| **Course** | course_id, course_code, title, credit_hours, semester |
| **Enrollment** | enrollment_id, student_id, course_id |
| **Attendance** | attendance_id, enrollment_id, date, status |
| **Assessment** | assessment_id, course_id, type, title, total_marks |
| **Marks** | marks_id, assessment_id, student_id, obtained_marks |
| **Prediction** | prediction_id, enrollment_id, risk_level, confidence, main_factors, created_at |
| **Alert** | alert_id, student_id, course_id, type, message, status, created_at |
| **Intervention** | intervention_id, alert_id, teacher_id, action, notes, date, outcome |

### 7.2 Entity Relationships (Overview)

```mermaid
erDiagram
    USER ||--o| STUDENT : "is a"
    USER ||--o| TEACHER : "is a"
    TEACHER ||--o{ COURSE : teaches
    STUDENT ||--o{ ENROLLMENT : has
    COURSE ||--o{ ENROLLMENT : has
    ENROLLMENT ||--o{ ATTENDANCE : records
    COURSE ||--o{ ASSESSMENT : contains
    ASSESSMENT ||--o{ MARKS : has
    STUDENT ||--o{ MARKS : receives
    ENROLLMENT ||--o{ PREDICTION : gets
    STUDENT ||--o{ ALERT : receives
    ALERT ||--o{ INTERVENTION : "handled by"
```

The detailed database schema will be provided in the Software Design Document (SDD).

---

## 8. Machine Learning Requirements

### 8.1 Problem Type

Supervised **classification**: predict a student's risk level (Low / Medium / High) from their academic data.

### 8.2 Input Features (Planned)

- Attendance percentage
- Average quiz marks (%)
- Average assignment marks (%)
- Mid-term exam marks (%)
- Previous semester GPA / CGPA
- Number of assessments missed

### 8.3 Dataset

- **Initial training:** the public UCI Student Performance dataset and/or a synthetic dataset generated to match the features above.
- **Later:** anonymized academic data, only if permission is granted by the department.

### 8.4 Candidate Algorithms

The following models will be trained and compared, and the best-performing one will be selected:

- Logistic Regression
- Decision Tree
- Random Forest

### 8.5 Process

1. Data cleaning (handling missing values, removing duplicates).
2. Feature preparation (scaling/normalization where needed).
3. Train-test split (e.g., 80% training, 20% testing).
4. Model training and comparison.
5. Evaluation using accuracy, precision, recall, F1-score, and confusion matrix.
6. Saving the selected model (e.g., with joblib) for use in the Flask application.

### 8.6 Explainability

For each prediction, the system will show the main contributing factors (for example, using feature importance from the Random Forest model) so teachers understand why a student is flagged.

---

## 9. Ethical and Privacy Considerations

- Predictions are **support tools only**; final decisions are made by teachers and advisors.
- Students will not be labeled publicly; risk information is visible only to the student, their teachers, and the admin.
- Only data needed for academic analysis will be collected.
- Real student data will only be used with the department's permission and in anonymized form for model training.
- Model performance and limitations will be reported honestly, including possible errors and bias.

---

## 10. Appendix

### 10.1 Development Tools

- Visual Studio Code
- Git and GitHub
- MySQL Workbench / phpMyAdmin
- Python virtual environment (venv)
- Web browser developer tools

### 10.2 Planned Project Timeline

| Phase | Activities |
|---|---|
| Phase 1 | Proposal and SRS |
| Phase 2 | Software Design Document (SDD): database schema, diagrams, UI mockups |
| Phase 3 | Core development: authentication, student/course management, attendance and marks |
| Phase 4 | ML model training, evaluation, and integration |
| Phase 5 | Dashboard, alerts, interventions, reports |
| Phase 6 | Testing, documentation, and final presentation |
