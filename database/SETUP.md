# MySQL 8.0 Database Setup Instructions

PlaceMentor AI is designed for **MySQL 8.0+** as its primary relational database, using SQLAlchemy ORM and `PyMySQL`.

## 1. Create the Database & Tables (MySQL)

```bash
mysql -u root -p < database/schema.sql
```

This creates the `placementor_ai` database (`utf8mb4_unicode_ci`) with all 16 normalized tables, foreign keys, unique constraints, and indexes.

## 2. Create a Dedicated Database User (Recommended)

```sql
CREATE USER 'placementor_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON placementor_ai.* TO 'placementor_user'@'localhost';
FLUSH PRIVILEGES;
```

## 3. Configure Environment Variables

Copy `.env.example` to `backend/.env` and update `DATABASE_URL`:

```env
DATABASE_URL=mysql+pymysql://placementor_user:your_strong_password@127.0.0.1:3306/placementor_ai
```

## 4. Seed Demo Data (Reproducible)

```bash
cd backend
python seed_db.py
```

This idempotently inserts clearly-labeled synthetic demo data: students across branches (CSE, IT, ECE, EE, ME, DS), companies, placement drives, applications, interview rounds, skills, certifications, projects, AI records, and QA test cases.

## 5. Optional: Local SQLite Mode (Zero-Config Dev & Automated Testing)

If MySQL credentials are not configured in your local environment, you can run the backend immediately with SQLite by setting:

```env
DATABASE_URL=sqlite:///placementor_dev.db
```

All SQLAlchemy models are portable between MySQL 8.0 and SQLite.
