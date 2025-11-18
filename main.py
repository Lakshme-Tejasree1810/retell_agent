from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from retell import Retell
from dotenv import load_dotenv
import os
from pymongo import MongoClient
from utils.helpers import create_agent
import requests
import json
# Load environment variables
load_dotenv()

app = FastAPI()

db_client = MongoClient(os.getenv("MONGODB_URI"))
db = db_client[os.getenv("MONGODB_DB_NAME")]
# Enable CORS so frontend (browser) can call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all for now (limit in prod)
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Retell client
client = Retell(api_key=os.getenv("RETELL_API_KEY"))

TOKEN_URL = "https://fhir.epic.com/interconnect-fhir-oauth/oauth2/token"
FHIR_BASE_URL = "https://fhir.epic.com/interconnect-fhir-oauth/api/FHIR/R4"
FHIR_BASE_URL2 = "https://fhir.epic.com/interconnect-fhir-oauth/api/FHIR/STU3"
SCOPES = "system/*.read system/*.search"

access_token = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJhdWQiOiJ1cm46b2lkOjEuMi44NDAuMTE0MzUwLjEuMTMuMC4xLjcuMy42ODg4ODQuMTAwIiwiY2xpZW50X2lkIjoiZDVmYWJiNWQtZjY5Yy00MjE0LThjMjEtZDZjZGM0Y2RhMDliIiwiZXBpYy5lY2kiOiJ1cm46ZXBpYzpPcGVuLkVwaWMtY3VycmVudCIsImVwaWMubWV0YWRhdGEiOiI1NnNVOHdSZ01CQ1NvUGxpZ2RSajc3Y1I3N1JnbjRqQlc1ZjY3aGZWQWJrVnRaLW5RaWJybUkwSVY1M0NTUWM4a0JDUXNkQ1NiNEJFZkM2anY2OWZOX3Z1Z29qU3VIdjdBQmRiQmNiQUZSV1NfQ0dhTTJRSFVEZmdhamtaX3BkeCIsImVwaWMudG9rZW50eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzYzNDQ3ODMyLCJpYXQiOjE3NjM0NDQyMzIsImlzcyI6InVybjpvaWQ6MS4yLjg0MC4xMTQzNTAuMS4xMy4wLjEuNy4zLjY4ODg4NC4xMDAiLCJqdGkiOiJkNjZhZjFkOS0wODA0LTRiYmQtYmUyNC1mNjI4NDk5YTA0ZmUiLCJuYmYiOjE3NjM0NDQyMzIsInN1YiI6ImV2TnAtS2hZd09PcUFabjFwWjJlbnVBMyJ9.XeSy7ED07gtQbNulk6yLaWozJZYrHHSQlSPdZNYAND1ZKoByC_caD8jfH_ulFinohmkT2dP52KyXo4ZgPNrDLAERo7laUmfAzxylxemfBxSsJa71JVxK0fUGWJJActA_96G9yK0Krk8ph_BJzUQXvwWkSlXNmmKKriogzuY5n9jR4Of-lvIro3MNE-qrN5p1QJ6_9cd-_r-Ncb1LwfZl2e9rrzERljunmifrKJP4SipSgRiHfi_FJC_SJdmOrj6m1bNeMc9dOH5Gs7Vy3V1ksy5yUk_-OTnQnrYUvT619rjBkaPm5Ga9SdjJFkIEnHyzVp4J6VIDTT5noSgl_RaHcQ"
# backend systems
access_token2 = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJhdWQiOiJ1cm46b2lkOjEuMi44NDAuMTE0MzUwLjEuMTMuMC4xLjcuMy42ODg4ODQuMTAwIiwiY2xpZW50X2lkIjoiY2M2NGJjMDYtNTJmNi00ODcxLTliMzUtMWI4NjZjY2I3ZDlhIiwiZXBpYy5lY2kiOiJ1cm46ZXBpYzpPcGVuLkVwaWMtY3VycmVudCIsImVwaWMubWV0YWRhdGEiOiJ6a1Bibl9tQVpjWS1FRWtYQjMtcVZWNWF6WkRnUTNaNHMxV3lhRDMxaE1iTlIxeGNPYmEyamx6TThCY3VFN3JlVS1fVVVPdldIeWpZdVd1REh1bDRxLUpiUzZUa2tEYjVIZUpCUDVYaTNMX0hWR21LclVmLUhmMXVKZ0NDOVprNSIsImVwaWMudG9rZW50eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzYzNDQ3ODg4LCJpYXQiOjE3NjM0NDQyODgsImlzcyI6InVybjpvaWQ6MS4yLjg0MC4xMTQzNTAuMS4xMy4wLjEuNy4zLjY4ODg4NC4xMDAiLCJqdGkiOiI5MDI1MGFkNC04NmUxLTRlNTMtYTE2Zi0zYTIxMDljMWNhOTAiLCJuYmYiOjE3NjM0NDQyODgsInN1YiI6ImV2TnAtS2hZd09PcUFabjFwWjJlbnVBMyJ9.E6dPi3D9eL1eJWoorXguGv_uJ5GFHXoRkJx4J5Y0pMkxeVi2y3OvcER2pOn7Nt6A2gzG8QPhaugFCJJcCJxLF82dM-glZVZ7gVzRwjUAsoG1jkktlbqOMY_7_EwI3_Pf0_5e6mUw7vGw6pp5xCm0UAgqUJIP85W1FCucfLqrdzWRAKnj756wMOAuXwH7mPJCsBApCz-B1qHJfhA15YOhesnbA-lMeA9nbiDkb9zQUsjS82P1ZDKqBhNW-pApGkf_TeIdch3I06wAeOi7cJFzjhvuN6Qgh7N7OgGq7pb57KrS2s5mvtNZHScG0U7OMjjuFw0VVgijRro3jD5TaPTQAQ"
# complete
headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/fhir+json"}
headers2 = {"Authorization": f"Bearer {access_token2}", "Accept": "application/fhir+json"}


@app.post("/create-webcall")
async def create_webcall():
    """
    Creates a Retell WebCall and returns call_id + access_token
    """
    try:
        
        agent_doc = db.agents.find_one({"singleton": True})
        if agent_doc is None:
            agent_id= create_agent()
            res=db.agents.insert_one({"agent_id":agent_id,"singleton": True})
            print("Created new agent with agent_id:", agent_id)
        else:
            agent_id=agent_doc["agent_id"]
            print("Fetched existing agent with agent_id:", agent_id)

        print("Using agent_id:", agent_id)

        # return {"agent_id": agent_id}
        response = client.call.create_web_call(
            agent_id=agent_id,
        )
        print("Created WebCall:", response)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/create_patient")
async def create_patient(req:Request):
    """
    Creates a patient in Retell and returns patient_id
    """
    try:
        data=await req.json()
        print(data)
        args = data.get("args", {})
        print("Args received for patient creation:", args)
        patient_info = {
            "Name": args.get("name"),
            "DOB": args.get("date_of_birth"),
            "Contact": args.get("phone_number"),
            "Gender": args.get("gender"),
            "Reason": args.get("reason"),
        }
        response=db.patients.insert_one(patient_info)
        patient_id=str(response.inserted_id)
        # return {"patient_id": patient_id}
        return "Patient Registration Successful"
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/inform")
async def information(request: Request):
    data=await request.json()
    print(data)
    args = data.get("args", {})
    print("Args received for inform:", args)
    contact = args.get("contact")
    name = args.get("name")
    birthdate = args.get("birthdate")

    print(contact)
    print(name)
    print(birthdate)
    url = f"{FHIR_BASE_URL}/Patient?given={name}&telecom={contact}&birthdate={birthdate}"
    resp = requests.get(url, headers=headers)
    read_data = resp.text  
    read_data = json.loads(read_data)
    print(read_data)

    if read_data:
        patient_id = read_data["entry"][0]["resource"]["id"]
        print(patient_id)
        result = db.patients.update_one(
            {"Contact": contact, "Name": name, "DOB": birthdate},  # Match criteria
            {"$set": {"patient_id": patient_id}}  # Field to update
        )

        if result.matched_count > 0:
            print("Updated MongoDB record successfully.")
        else:
            print("No matching record found in MongoDB.")
        return {"patient_id": patient_id}
    else:
        raise HTTPException(status_code=404, detail="Patient not found")
 


@app.post("/appoint")
async def information(request: Request):
    data=await request.json()
    print("ssssssssskkkkk",data)
    args = data.get("args", {})
    contact = args.get("contact")
    print(contact)
    if contact:
        patient = db.patients.find_one({"Contact": contact})
        if patient:
            patient_id = patient.get("patient_id")
    else:
         patient_id=args.get("patient_id")

    print("ksrrrr",patient_id)
    url = f"{FHIR_BASE_URL2}/Appointment?patient={patient_id}"
    resp = requests.get(url, headers=headers2)
    read_data = resp.text  
    read_data = json.loads(read_data)
    print(read_data)

    if read_data:
        appointment_id = read_data["entry"][0]["resource"]["id"]
        print(appointment_id)
        return {"appointment_id": appointment_id}
    else:
        raise HTTPException(status_code=404, detail="Patient not found")
    

@app.get("/")
def home():
    return {"status": "Retell WebCall FastAPI Server is running!"}
