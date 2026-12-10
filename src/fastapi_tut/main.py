from fastapi import FastAPI
from fastapi import HTTPException
from .database import conn
from .database import cursor
from .schemas import EmployeeCreate,ChatRequest
from fastapi.middleware.cors import CORSMiddleware
import json,os
from openai import OpenAI
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from .rag import generate_vectors, ask_rag


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("BASE_URL")

print(api_key, base_url)

app = FastAPI()


# using static files
app.mount(
    "/static",
    StaticFiles(directory=PROJECT_ROOT / "frontend"),
    name="static"
)
# Automatically reads OPENAI_API_KEY from your environment variables
client = OpenAI(api_key=api_key, base_url=base_url)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return FileResponse(PROJECT_ROOT / "frontend" / "index.html")

@app.post("/generate-vectors")
def create_vectors():
    count = generate_vectors()
    return {
        "message":"Vector DB Created",
        "records":count
    }


def ask_llm(prompt: str) -> str:
    """
    Sends prompt to LLM and returns only the text response.
    """

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a concise, helpful HR assistant for an "
                    "Employee Management System. "
                    "Answer questions strictly from the employee database. "
                    "If information is unavailable, say so."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=500
    )

    print("Response Type:", type(response))
    print("Response:", response)

    # If response object
    if hasattr(response, "choices"):
        return response.choices[0].message.content

    # If already string
    return str(response)

# adding chatbot feature
@app.post("/chat")
def chat_with_openai(req: ChatRequest):

    try:
#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 name,
#                 age,
#                 salary,
#                 designation
#             FROM employees
#             """
#         )

#         rows = cursor.fetchall()

#         employees_data = [
#             {
#                 "id": row[0],
#                 "name": row[1],
#                 "age": row[2],
#                 "salary": float(row[3]),
#                 "designation": row[4]
#             }
#             for row in rows
#         ]

#         prompt = f"""
# Employee Database:
# {json.dumps(employees_data, indent=2)}

# Question:
# {req.message}
# """

        reply = ask_rag(req.message)

        return {
            "reply": reply
        }

    except Exception as e:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.get("/api")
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
    generate_vectors()
    return {
        "message": "Employee added successfully"
    }


# Get All Employees
@app.get("/employee")
def get_all_employees():

    if not conn.is_connected():
        conn.reconnect(attempts=3, delay=2)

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
    generate_vectors()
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
    generate_vectors()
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