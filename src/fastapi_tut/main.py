from fastapi import FastAPI
from fastapi import HTTPException
from .database import conn
from .database import cursor
from .schemas import EmployeeCreate,ChatRequest
from fastapi.middleware.cors import CORSMiddleware
import json,os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
app = FastAPI()
# Automatically reads OPENAI_API_KEY from your environment variables
client = OpenAI(api_key=api_key)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# adding chatbot feature
@app.post("/chat")
def chat_with_openai(req: ChatRequest):
    # 1. Fetch live employee records from SQLite
    cursor.execute("SELECT id, name, age, salary, designation FROM employees")
    rows = cursor.fetchall()

    employees_data = [
        {
            "id": r[0],
            "name": r[1],
            "age": r[2],
            "salary": r[3],
            "designation": r[4]
        }
        for r in rows
    ]

    try:
        # 2. Send database context + user question to OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a concise, helpful HR assistant for an Employee Management System. "
                        "Answer questions strictly based on the provided employee database JSON. "
                        "Keep answers short and clear. If the answer isn't in the data, say so."
                    )
                },
                {
                    "role": "user",
                    "content": f"Employee Database:\n{json.dumps(employees_data)}\n\nQuestion: {req.message}"
                }
            ]
        )

        return {"reply": response.choices[0].message.content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI Error: {str(e)}")

@app.get("/")
def home():
    return {
        "message": "Employee Management API"
    }


# Add Employee
@app.post("/add-employee")
def add_employee(emp: EmployeeCreate):

    # cursor.execute(
    #     "SELECT * FROM employees WHERE id=%i",
    #     (emp.id)
    # )

    if cursor.fetchone():
        raise HTTPException(
            status_code=400,
            detail="Employee already exists"
        )

    cursor.execute(
        """
        INSERT INTO employees(
            name,
            age,
            salary,
            designation
        )
        VALUES(%s,%s,%s,%s)
        """,
        (
            emp.name,
            emp.age,
            emp.salary,
            emp.designation
        )
    )

    conn.commit()

    return {
        "message": "Employee added successfully"
    }


# Get All Employees
@app.get("/employee")
def get_all_employees():

    cursor.execute("SELECT * FROM employees")

    rows = cursor.fetchall()

    result = []

    for row in rows:
        result.append(
            {
                "id": row[0],
                "name": row[1],
                "age": row[2],
                "salary": row[3],
                "designation": row[4]
            }
        )

    return result


# Get Employee By Id
@app.get("/employee/{emp_id}")
def get_employee(emp_id: int):

    cursor.execute(
        "SELECT * FROM employees WHERE id=%s",
        (emp_id,)
    )

    emp = cursor.fetchone()

    if not emp:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return {
        "id": emp[0],
        "name": emp[1],
        "age": emp[2],
        "salary": emp[3],
        "designation": emp[4]
    }


# Delete Employee
@app.delete("/employee/{emp_id}")
def delete_employee(emp_id: int):

    cursor.execute(
        "SELECT * FROM employees WHERE id=%s",
        (emp_id,)
    )

    emp = cursor.fetchone()

    if not emp:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    cursor.execute(
        "DELETE FROM employees WHERE id=%s",
        (emp_id,)
    )

    conn.commit()

    return {
        "message": "Employee deleted"
    }


# Update Employee
@app.put("/employee/{emp_id}")
def update_employee(
    emp_id: int,
    emp: EmployeeCreate
):

    cursor.execute(
        "SELECT * FROM employees WHERE id=%s",
        (emp_id,)
    )

    if not cursor.fetchone():
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    cursor.execute(
        """
        UPDATE employees
        SET name=%s,
            age=%s,
            salary=%s,
            designation=%s
        WHERE id=%s
        """,
        (
            emp.name,
            emp.age,
            emp.salary,
            emp.designation,
            emp_id
        )
    )

    conn.commit()

    return {
        "message": "Employee updated"
    }


# Search Employee By Name
@app.get("/employee/search/{name}")
def search_employee(name: str):

    cursor.execute(
        """
        SELECT * FROM employees
        WHERE name LIKE %s
        """,
        (f"%{name}%",)
    )

    rows = cursor.fetchall()

    result = []

    for row in rows:
        result.append(
            {
                "id": row[0],
                "name": row[1],
                "age": row[2],
                "salary": row[3],
                "designation": row[4]
            }
        )

    return result


# Employees Above Salary
@app.get("/salary-above/{salary}")
def salary_above(salary: float):

    cursor.execute(
        """
        SELECT * FROM employees
        WHERE salary > %s
        """,
        (salary,)
    )

    rows = cursor.fetchall()

    return [
        {
            "id": row[0],
            "name": row[1],
            "age": row[2],
            "salary": row[3],
            "designation": row[4]
        }
        for row in rows
    ]


# Employee Count
@app.get("/employee-count")
def employee_count():

    cursor.execute(
        "SELECT COUNT(*) FROM employees"
    )

    count = cursor.fetchone()[0]

    return {
        "total_employees": count
    }


# Highest Salary Employee
@app.get("/highest-salary")
def highest_salary():

    cursor.execute(
        """
        SELECT *
        FROM employees
        ORDER BY salary DESC
        LIMIT 1
        """
    )

    emp = cursor.fetchone()

    if not emp:
        return {"message": "No employees found"}

    return {
        "id": emp[0],
        "name": emp[1],
        "age": emp[2],
        "salary": emp[3],
        "designation": emp[4]
    }


# Lowest Salary Employee
@app.get("/lowest-salary")
def lowest_salary():

    cursor.execute(
        """
        SELECT *
        FROM employees
        ORDER BY salary ASC
        LIMIT 1
        """
    )

    emp = cursor.fetchone()

    if not emp:
        return {"message": "No employees found"}

    return {
        "id": emp[0],
        "name": emp[1],
        "age": emp[2],
        "salary": emp[3],
        "designation": emp[4]
    }