# 🛠 Internal Ticket-Tracking Tool

A simple and efficient internal ticket management system built with **FastAPI**, **SQLite**, and **HTML/CSS**.  
It helps teams track issues, assign tasks, and monitor progress in real time.

---

## 📌 Features

- User Authentication (Login/Logout)
- Create, Edit, and Close Tickets
- Assign Tickets to Specific Team Members
- Track Ticket Status (Open, In Progress, Closed)
- Search and Filter Tickets
- Responsive Design for Mobile & Desktop
- Export Ticket Data to CSV

---

## 🚀 Tech Stack

- **Backend:** FastAPI (Python)
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **Other:** Jinja2 Templates

---

## 📂 Project Structure

ticket_app/
│
├── main.py # Main FastAPI application
├── database.py # Database connection & models
├── models.py # ORM Models
├── templates/ # HTML templates
│ ├── base.html
│ ├── login.html
│ ├── tickets.html
│ └── ticket_form.html
├── static/ # CSS, JS, and images
│ └── ticket.css
├── requirements.txt # Dependencies
└── README.md # Project Documentation

2️⃣ Create a virtual environment in cmd
python -m venv venv

3️⃣ Activate the virtual environment in cmd
venv\Scripts\activate

4️⃣ Install dependencies in cmd
pip install -r requirements.txt

5️⃣ Run the app in cmd
uvicorn main:app --reload

6️⃣ Open in browser
http://127.0.0.1:8000

## Screenshots

### Login Page
![Login_form](screenshots/login_form.png)

### Ticket_list
![Ticket_list](screenshots/ticket_list.png)

### Create_ticket
![Create_ticket](screenshots/create_ticket.png)

### Example Ticket Data:

| Ticket Title           | Status      | Assignee      |
| ---------------------- | ----------- | ------------- |
| Website Login Issue    | Open        | John Smith    |
| Printer Not Responding | In Progress | Priya Sharma  |
| Email Not Sending      | Closed      | David Johnson |

### License
This project is licensed under the MIT License.
Feel free to modify and use it in your organization.

## Contributing
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## Contact
Email: williambutcher496@gmail.com
