\# Personal Finance \& Expense Tracker



\## About the Project

Personal Finance \& Expense Tracker is a web-based application developed using Python, Flask, MySQL, HTML, CSS and Chart.js.



It helps users manage their personal income and expenses, set monthly budgets and monitor their financial activities through a simple dashboard.



\## Features



\- User Registration and Login

\- Secure Password Hashing

\- Add Income and Expenses

\- Manage Transaction Categories

\- View Transaction History

\- Search Transactions

\- Delete Transactions

\- Set Monthly Budget

\- Calculate Monthly Expenses

\- Track Remaining Budget

\- Over-Budget Warning

\- Financial Summary Dashboard

\- Income vs Expense Bar Chart

\- Expense Category Pie Chart



\## Technologies Used



\- Python

\- Flask

\- MySQL

\- HTML

\- CSS

\- Chart.js



\## Project Structure



```text

ExpenseTracker/

│

├── app.py

├── db.py

├── test\_db.py

├── .gitignore

│

├── templates/

│   ├── dashboard.html

│   ├── login.html

│   ├── register.html

│   ├── add\_transaction.html

│   ├── search.html

│   └── budget.html

│

└── static/

&#x20;   └── style.css

```



\## Installation and Setup



1\. Clone the repository.

2\. Create and activate a Python virtual environment.

3\. Install the required Python packages.

4\. Create a MySQL database named `expense\_tracker\_db`.

5\. Create the required database tables.

6\. Set the MySQL password using the `DB\_PASSWORD` environment variable.

7\. Set the Flask secret key using the `FLASK\_SECRET\_KEY` environment variable.

8\. Run the application.



\## Run the Application



```bash

python app.py

```



Open your browser and visit:



```text

http://127.0.0.1:5000

```



\## Author



BCA Student

