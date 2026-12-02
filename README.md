# Student Performance & Placement Readiness Analyzer

A beginner-friendly Flask + SQLite project. Students enter their academic details and skill levels; the app calculates a transparent readiness score, gives improvement suggestions, and displays records on an analytics dashboard.

## Features
- Student input form (branch, semester, CGPA, attendance and skills)
- Weighted placement-readiness score out of 100
- Three result categories: Placement Ready, Almost Ready, Needs Improvement
- Personalized suggestions based on low-scoring areas
- Dashboard with summary cards, charts and student records
- SQLite database created automatically
- Delete student records

## Tech stack
- Python and Flask
- SQLite
- HTML, CSS and JavaScript
- Chart.js (loaded from CDN)

## Run on Windows (VS Code)

1. Extract the ZIP and open the `student_placement_readiness_analyzer` folder in VS Code.
2. Open Terminal in that folder.
3. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

4. Install dependencies:

   ```powershell
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

5. Start the application:

   ```powershell
   .\venv\Scripts\python.exe app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

Using the venv's Python executable directly avoids the common PowerShell `Activate.ps1` execution-policy issue.

## How the score works

| Parameter | Weight |
|---|---:|
| CGPA (out of 10) | 20 |
| Attendance | 10 |
| Coding skills | 15 |
| Aptitude | 10 |
| Communication | 10 |
| DSA skills | 10 |
| Projects (maximum 4 counted) | 15 |
| Internship experience | 5 |
| Resume ready | 5 |
| **Total** | **100** |

The score is a project-defined indicator for learning/demo purposes. It is not an actual employer selection rule or a guarantee of placement.

## Project structure

```text
student_placement_readiness_analyzer/
│
├── app.py
├── requirements.txt
├── README.md
├── placement.db          # created automatically after first run
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── add_student.html
│   └── result.html
└── static/
    └── style.css
```

## Possible future improvements
- Login for students and placement officers
- Export report as PDF/Excel
- Separate admin dashboard
- Compare progress over time
- Add tests for the scoring function
