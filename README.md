# Employee Management System with RAG Chatbot

A simple Employee Management System built using **FastAPI**, **MySQL**, **ChromaDB**, and **OpenAI API**.

The application provides:

- Employee CRUD Operations
- Employee Search
- Salary-Based Queries
- Employee Statistics
- RAG (Retrieval Augmented Generation) Chatbot
- Vector Search using ChromaDB
- Frontend built with HTML, CSS, and JavaScript

---

## Features

### Employee Management

- Add Employee
- View All Employees
- Get Employee by ID
- Update Employee
- Delete Employee
- Search Employees by Name
- Find Employees Above a Given Salary
- Find Highest Paid Employee
- Find Lowest Paid Employee
- Employee Count

### AI Chatbot (RAG)

The chatbot answers questions based on employee data stored in the database.

Example questions:

- Who is working as a Software Engineer?
- What is the salary of Pranav?
- List all employees above 50000 salary.
- Who is the highest paid employee?
- How many employees are present in the database?

---

## Tech Stack

### Backend

- FastAPI
- Python
- MySQL
- OpenAI API
- ChromaDB

### Frontend

- HTML
- CSS
- JavaScript
- Fetch API

### Database

- MySQL

### Vector Database

- ChromaDB

---

## Project Structure

```text
project/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── src/
│   └── fastapi_tut/
│       ├── main.py
│       ├── database.py
│       ├── schemas.py
│       └── rag.py
│
├── chroma_db/
│
├── .env
├── README.md
└── requirements.txt