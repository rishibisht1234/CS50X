# LedgerLite
#### Video Demo: https://youtu.be/c_x3LxoroC4
#### Author: Rishi Bisht
#### GitHub: rishibisht1234
#### edX: bishtrishi1234
#### Location: Beas, Punjab, India
#### Date Recorded: July 1, 2026

#### Description:
LedgerLite is a web-based personal finance tracker created as my CS50x final project. The purpose of the project is to help a user keep a simple record of income and expenses without needing to use a spreadsheet. The application allows a user to register for an account, log in, create transactions, organize those transactions by category, and view a monthly summary of their finances. It is designed for everyday use, especially for students or individuals who want to understand where their money is going each month.

The main screen of the project is the dashboard. After logging in, the user sees the selected month, total income, total expenses, and the remaining balance. Below the summary cards, the user can filter transactions by month, transaction type, or search text. This makes it possible to quickly answer questions such as how much was spent on food this month, what income was recorded, or whether a particular transaction has already been entered. The dashboard also displays top categories, which gives the user a quick overview of the areas where they are earning or spending the most.

The project uses Python and Flask for the backend. Flask handles routing, form submissions, sessions, validation, and rendering templates. SQLite is used as the database because it is lightweight, simple to run locally, and appropriate for a CS50 final project. The frontend is written with HTML, CSS, and JavaScript. The JavaScript is intentionally small but useful: it updates the category dropdown on the transaction form so that income categories appear when the user selects income, and expense categories appear when the user selects expense.

The file `app.py` contains the main application logic. It defines all Flask routes, including registration, login, logout, the dashboard, transaction creation, transaction editing, transaction deletion, and category creation. It also contains helper functions for database access, password checking, login protection, amount validation, date validation, and automatic creation of default categories for new users. I used password hashing through Werkzeug instead of storing plain text passwords, which is an important security decision.

The file `schema.sql` defines the database structure. There are three main tables: `users`, `categories`, and `transactions`. The `users` table stores each account with a unique username and password hash. The `categories` table stores income and expense categories for each user. The `transactions` table stores the amount, description, type, category, and date of each transaction. Foreign keys connect categories and transactions to users, which keeps each user's data separate.

The `templates` folder contains the HTML pages for the project. `base.html` is the shared layout used by the other pages. It contains the navigation bar, page structure, stylesheet link, script link, and flash message display. `login.html` and `register.html` contain the authentication forms. `dashboard.html` displays the monthly summary, filters, transactions table, and top categories list. `transaction_form.html` is used for both adding and editing transactions. `categories.html` lets the user add custom categories and view existing ones.

The `static/styles.css` file contains the visual design of the application. I wanted the app to feel clean and practical rather than decorative, because it is a tool for tracking financial information. The layout uses cards for summaries, tables for transaction data, and responsive CSS so the interface works on smaller screens. The `static/app.js` file contains the frontend behavior for category filtering and delete confirmation.

One design choice I made was to separate categories from transactions instead of storing only category text inside each transaction. This makes the database more organized and lets the application support custom user categories. Another design choice was to keep the app focused on manual tracking instead of adding too many advanced features. A personal finance tracker can become complicated very quickly, but for this project I wanted the core workflow to be complete and reliable: log in, add records, review totals, and manage categories.

To run the project, install the requirements with `pip install -r requirements.txt`, initialize the database with `flask --app app init-db`, and start the server with `flask --app app run`. Then open the local URL printed by Flask, usually `http://127.0.0.1:5000`. The application will create the SQLite database inside the `instance` folder when initialized.

Overall, LedgerLite demonstrates many concepts from CS50x, including web development, routes, forms, sessions, SQL tables, relationships between database tables, validation, password hashing, CRUD operations, and frontend interactivity. I built it as a practical project that could continue to grow after the course, with possible future features such as charts, budgets, CSV export, recurring transactions, and deployment online.
