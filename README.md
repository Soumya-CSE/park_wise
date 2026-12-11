# 🅿️ Smart Parking Management System

A full-stack **Smart Parking Management System** built using **Python Flask, SQLite, HTML, CSS, and JavaScript**.

The application automates parking operations, including vehicle entry and exit, smart slot allocation, automatic billing, reservations, role-based access control, and audit logging.

---

## 📸 Screenshots

### 1. Dashboard
Displays real-time parking occupancy, vehicle statistics, parking slot status, currently parked vehicles, and revenue information.

![Smart Parking Dashboard](docs/screenshots/dashboard.png)

### 2. Vehicle Entry & Exit

| Vehicle Entry | Live Fee Quote |
|---|---|
| ![Vehicle Entry](docs/screenshots/entry-ticket.png) | ![Fee Quote](docs/screenshots/exit-quote.png) |
| Issues parking tickets and automatically assigns slots. | Displays the current parking fee before checkout. |

### 3. Billing & Reservations

| Exit Receipt | Reservations |
|---|---|
| ![Exit Receipt](docs/screenshots/exit-receipt.png) | ![Reservations](docs/screenshots/reservations.png) |
| Automatically calculates parking charges. | Allows users to reserve parking slots for 30 minutes. |

### 4. Parking History

Search and view previous parking sessions, including vehicle numbers, entry and exit times, and payment details.

![Parking History](docs/screenshots/history.png)

### 5. Admin Management

| Slot Management | Audit Log |
|---|---|
| ![Admin Slots](docs/screenshots/admin-slots.png) | ![Audit Log](docs/screenshots/audit-log.png) |
| Add parking slots and manage maintenance status. | Track system activities, user actions, and IP addresses. |

### 6. Login Page

![Login Page](docs/screenshots/login.png)

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🅿️ Slot Management | 38 default parking slots for bikes, cars, and trucks across multiple floors. |
| 🧠 Smart Allocation | Automatically assigns the nearest available parking slot. |
| 🚗 Vehicle Entry & Exit | Vehicle registration, ticket generation, and duplicate-entry prevention. |
| 💰 Automatic Billing | Calculates parking charges based on duration and vehicle type. |
| 📅 Reservations | Reserve parking slots for 30 minutes with automatic expiry. |
| 📊 Dashboard | Real-time occupancy, parking status, and revenue statistics. |
| 📜 Parking History | Searchable records of previous parking sessions. |
| 🔐 Authentication | Password hashing, login lockout, CSRF protection, and role-based access. |
| 🛡️ Security | Security headers, CSP, parameterized SQL, and open-redirect protection. |
| 📝 Audit Logging | Records important activities with user information and IP addresses. |
| 🔌 REST API | JSON endpoints for parking entry, exit, billing, slots, and status. |

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML5 | Frontend structure |
| CSS3 | UI styling |
| JavaScript | Frontend interactions |
| Jinja2 | Dynamic HTML templates |
| Pytest | Automated testing |
| Gunicorn | Production WSGI server |
| Docker | Containerization |

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/smart-parking.git
cd smart-parking
```

### 2. Create a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python app.py
```

### 5. Open in Browser

```text
http://127.0.0.1:5000
```

---

## 🔑 Default Login Credentials

The following demo accounts are created when the database is initialized for the first time.

| Username | Password | Role |
|---|---|---|
| admin | Admin@12345 | Administrator |
| attendant | Attend@12345 | Parking Attendant |

**Security Notice:** Change the default passwords before deployment or real-world use. Set the following environment variables before the first database initialization.

```bash
SECRET_KEY="your-long-random-secret"
ADMIN_PASSWORD="your-strong-admin-password"
ATTENDANT_PASSWORD="your-strong-attendant-password"
```

---

## 💳 Parking Billing System

The system automatically calculates parking fees based on vehicle type and parking duration.

### Billing Rules

- First-hour flat rate.
- Additional charges for every started hour.
- Maximum daily parking charge.
- First 10 minutes are free.
- Additional lost-ticket penalty.
- Live fee estimation before checkout.

### Example: Car Parking Charges

| Parking Duration | Parking Fee |
|---|---:|
| 8 minutes | ₹0 |
| 45 minutes | ₹30 |
| 2 hours 10 minutes | ₹70 |
| 9 hours or more | ₹200 (daily cap) |
| Lost ticket | Applicable fee + ₹100 |

---

## 🔌 REST API Endpoints

All API endpoints require an authenticated user session.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/status` | Get parking occupancy and revenue information. |
| GET | `/api/slots` | Retrieve all parking slots and their status. |
| POST | `/api/entry` | Register a vehicle and allocate a parking slot. |
| POST | `/api/exit` | Process vehicle checkout and generate a receipt. |
| GET | `/api/quote/<plate>` | Calculate the current parking fee estimate. |

### Example API Request

**Vehicle Entry**

```json
{
  "plate": "WB12AB1234",
  "vehicle_type": "car"
}
```

**Vehicle Exit**

```json
{
  "plate": "WB12AB1234"
}
```

---

## 🔐 Security Implementation

Security is an important part of this application.

- Password hashing for secure authentication.
- Account lockout after 5 failed login attempts for 10 minutes.
- CSRF token validation.
- Role-based access control (Admin and Attendant).
- Open-redirect protection.
- Security headers and Content Security Policy.
- Parameterized SQL queries to prevent SQL injection.
- Automatic HTML escaping through Jinja2.
- Admin-only audit log access.

---

## 🧪 Testing

The project includes automated tests using Pytest.

Run the test suite:

```bash
python -m pytest -q
```

**22 automated tests** cover:

- Billing calculations.
- Authentication and login lockout.
- Role-based permissions.
- CSRF protection.
- Open-redirect protection.
- Vehicle entry and exit.
- Parking lot capacity.
- Reservation management.
- Slot maintenance.
- Audit logging.
- Security headers.

---

## 📁 Project Structure

```text
smart_parking/
│
├── app.py                 # Flask application and routes
├── services.py            # Parking business logic
├── billing.py             # Automatic billing calculations
├── db.py                  # Database initialization
├── config.py              # Application configuration
├── schema.sql             # Database schema
├── wsgi.py                # Production entry point
│
├── templates/             # HTML templates
├── static/                # CSS and JavaScript
│
├── docs/
│   └── screenshots/       # Application screenshots
│       ├── dashboard.png
│       ├── entry-ticket.png
│       ├── exit-quote.png
│       ├── exit-receipt.png
│       ├── reservations.png
│       ├── history.png
│       ├── admin-slots.png
│       ├── audit-log.png
│       └── login.png
│
├── tests/                 # Automated test cases
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## 🚀 Deployment

### Using Gunicorn

```bash
pip install gunicorn
gunicorn -b 0.0.0.0:8000 -w 1 wsgi:app
```

### Using Docker

```bash
docker build -t smart-parking .
```

```bash
docker run -p 8000:8000 \
  -v parking-data:/data \
  -e SECRET_KEY=change-me \
  -e ADMIN_PASSWORD=change-me \
  -e ATTENDANT_PASSWORD=change-me \
  smart-parking
```

**Note:** SQLite is configured for a single-worker deployment. For multi-worker scaling, consider migrating to PostgreSQL. Use HTTPS and secure session cookies in production.

---

## 🔮 Future Enhancements

- UPI and online payment gateway integration.
- Automatic Number Plate Recognition (ANPR).
- Email and SMS reservation notifications.
- PostgreSQL database integration.
- Advanced analytics and revenue reports.
- CSV export functionality.
- Mobile-friendly parking management interface.

---

## 👨‍💻 Author

**Soumya Kanti Hazra**

B.Tech Computer Science & Engineering  
JIS College of Engineering

**GitHub:** [Soumya-CSE](https://github.com/Soumya-CSE)

---

⭐ If you find this project useful, consider giving the repository a star!

*Built with Python, Flask, SQLite, and a focus on smarter and more secure parking management.*
