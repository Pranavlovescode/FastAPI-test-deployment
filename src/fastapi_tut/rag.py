import os
import chromadb

from openai import OpenAI
from chromadb.config import Settings

from .database import cursor

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("BASE_URL")
)

chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = chroma_client.get_or_create_collection(
    name="employees"
)

def get_embedding(text: str):
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding

def fetch_employees():
    cursor.execute(
        """
        SELECT * FROM employees
        """
    )
    return cursor.fetchall()

def generate_vectors():
    rows = fetch_employees()

    existing = collection.get()

    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    for row in rows:
        emp_id = str(row[0])

        document = f"""
        Employee ID : {row[0]}
        Name : {row[1]}
        Age : {row[2]}
        Salary : {row[3]}
        Designation : {row[4]}
        """

        embedding = get_embedding(document)

        collection.add(
            ids=[emp_id],
            documents=[document],
            embeddings=[embedding],
            metadatas=[
                {
                    "employee_id": row[0],
                    "name": row[1]
                }
            ]
        )

    return len(rows)

def retrieve_relevant_docs(question: str):
    query_embedding = get_embedding(question)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5
    )
    return results["documents"][0]


def ask_rag(question: str):
    docs = retrieve_relevant_docs(question)
    context = "\n\n".join(docs)
    prompt = f"""
                Use only the employee information below.
                {context}
                User will ask any questions regarding the data to you and the same provided on the frontend screen. Provide the answers in satifactory format, in such a way that the user will not ask the questions again. If any questions asked regarding salary always consider the currency used in the salary as Indian Rupees, don't user dollar.
                User may ask tricky and confusing questions don't halucinate and if needed deep think on the data and answer, there may be posibility that ans is in the data provided. Go through the relevant data only, and in case needed used other references too.
                Question:
                {question}
                If answer is not present, say:
                'I could not find that information.'
                """

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are an Employee Assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content