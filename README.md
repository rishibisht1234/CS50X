# CS50x – Introduction to Computer Science

My solutions and projects from **Harvard University's CS50x: Introduction to Computer Science**. This repository documents my progress through the course and the concepts I practised across C, Python, SQL, web development, and Flask.

The course helped me build a stronger foundation in problem-solving, programming fundamentals, algorithms, data structures, databases, and full-stack web development.

## Repository Structure

The repository is organised by problem set:

| Folder | Topics and selected work |
|---|---|
| `problemSet1` | C fundamentals, conditionals, loops, and basic algorithms — Hello, Mario, and Credit |
| `problemSet2` | Arrays, strings, command-line arguments, and text processing — Caesar, Readability, and Scrabble |
| `problemSet3` | Algorithms and election simulations — Plurality, Runoff, and sorting exercises |
| `problemSet4` | Memory, image processing, and file handling — Filter, Recover, and Volume |
| `problemSet5` | Data structures, memory management, and hash tables — Inheritance and Speller |
| `problemSet6` | Python programming — Python versions of earlier exercises and DNA sequence matching |
| `problemSet7` | SQL and relational databases — Movies, Songs, and Fiftyville |
| `problemSet8` | HTML, CSS, JavaScript, and front-end development — Homepage and Trivia |
| `problemSet9` | Flask, Python, SQL, and web application development — Birthdays and Finance |
| `Final Project` | **LedgerLite**, a personal finance tracker built with Flask and SQLite |

> Folder and exercise names reflect the work currently included in this repository. Not every course exercise is necessarily represented.

## Final Project: LedgerLite

**LedgerLite** is a web-based personal finance tracker built for the CS50x final project. It helps users record income and expenses, organise transactions into categories, and review their monthly financial activity.

### Features

- User registration, login, and logout
- Password hashing using Werkzeug
- Add, edit, and delete income and expense transactions
- Default categories and support for custom categories
- Monthly income, expense, and balance summaries
- Filter transactions by month and type
- Search transactions by description or category
- Category-wise spending and income overview
- SQLite database with related users, categories, and transactions

### Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Authentication:** Flask sessions and Werkzeug password hashing

### Run LedgerLite Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/rishibisht1234/CS50X.git
   cd CS50X
   ```

2. Move into the final project directory:

   ```bash
   cd "Final Project"
   ```

3. (Recommended) Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Set a secret key (recommended):

   **Windows PowerShell**
   ```powershell
   $env:SECRET_KEY = "replace-with-a-long-random-secret"
   ```

   **macOS / Linux**
   ```bash
   export SECRET_KEY="replace-with-a-long-random-secret"
   ```

6. Initialise the database and start the Flask development server:

   ```bash
   flask --app app init-db
   flask --app app run
   ```

7. Open the local address shown in the terminal, usually:

   `http://127.0.0.1:5000`

The SQLite database is created in the application's `instance` directory.

## Certificate

I earned the **CS50x: Introduction to Computer Science** certificate from Harvard University.

[![CS50x Certificate](https://certificates.cs50.io/cb847162-9e05-4729-ba02-473cf1cd9c0f.png?size=letter)](https://certificates.cs50.io/cb847162-9e05-4729-ba02-473cf1cd9c0f.png?size=letter)

[View certificate](https://certificates.cs50.io/cb847162-9e05-4729-ba02-473cf1cd9c0f.png?size=letter)

## Skills Practised

- C programming and Python
- Problem-solving and algorithmic thinking
- Arrays, strings, pointers, memory, and data structures
- Searching, sorting, and hash tables
- SQL and relational database design
- HTML, CSS, and JavaScript
- Flask routes, templates, sessions, and form handling
- CRUD operations, input validation, and password hashing
- Building and organising complete web applications

## About CS50x

[CS50x: Introduction to Computer Science](https://cs50.harvard.edu/x/) is Harvard University's introduction to the intellectual enterprises of computer science and the art of programming.

This repository is my personal record of the exercises and projects I completed while studying the course. The course problem sets and specifications belong to CS50/Harvard; this repository contains my own implementations and learning work.

## Author

**Rishi Bisht**

- GitHub: [@rishibisht1234](https://github.com/rishibisht1234)
- LinkedIn: [Rishi Bisht](https://www.linkedin.com/in/rishi-bisht-476383360/)

---

If you find this repository useful, feel free to explore the problem sets and the LedgerLite final project.
