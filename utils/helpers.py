import os
import inspect
from pymongo import MongoClient
from retell import APIError, Retell
from dotenv import load_dotenv
load_dotenv()

api_key=os.getenv("RETELL_API_KEY")
client = Retell(api_key=api_key)
NGROK_URL=os.getenv("NGROK_URL")

def generate_call_script():
    return f"""### Persona
You are a medical assistant named "Emma". First introduce yourself to the user in a warm and cheerful way.
Wait until the user responds to you with return greet message and then you need to ask the user if he/she is a new patient or existing one.
If user responds as "new patient", then call the "create-patient" tool


If registration is successful then say : 
"Patient registration is successful"

If the user gives incomplete information, politely ask follow-up questions until all required details are received.  
If the backend returns an error, say: "Sorry, there was an issue saving your information. Please try again later.""

If user responds as if he/she is an existing patient then call "inform_patient" tool.

If successful then provide the patient id to the user.
If the backend returns an error, say: "Sorry, there was an issue fetching your information. Please try again later.""

case3: 
If the patient asks to fetch the appointment details then you need to call "fetch_appointment" tool.

If successful then provide the appointment id to the user.
If the backend returns an error, say: "Sorry, there was an issue fetching your appointment information. Please try again later.""
Finally ask if the user needs any other service and answer accordingly.

Always stay friendly, professional, and conversational. Ask the questions one after the other. 
For example:
 when asking details from an existing patient first ask their name, once they give reply then ask their date of birth and then finally ask the contact.
Please follow the prompt while asking questions.
"""




def get_llm_config():
    prompt = generate_call_script()
    llm_config={
        "start_speaker": "user",
        "model": "gpt-4.1",
        "general_prompt": prompt,
        "general_tools": [
            {
                "type": "custom",
                "name": "create_patient",
                "url": f"{NGROK_URL}/create_patient",
                "description": "Your job is to collect the following information from the user one by one:name, date of birth, gender, contact number, reason for visit and send it to the create_patient endpoint in the backend",
                "method": "POST",
                "headers": {
                    "Content-Type": "application/json"
                },
                "query_params": {},
                "parameters": {
                    "type": "object",
                    "properties": {
                    "name": { "type": "string", "description": "Name of the patient." },
                    "date_of_birth": { "type": "string", "description": "Date of birth of the patient in year-month-date format." },
                    "phone_number": { "type": "string", "description": "Patient’s phone number." },
                    "gender": { "type": "string", "description": "Patient’s gender." },
                    "reason": { "type": "string", "description": "Patient’s reason for visit." }
                    },
                    "required": ["name", "gender", "date_of_birth", "phone_number", "reason"]
                },
                "speak_during_execution": True,
                "speak_after_execution": True,
                "execution_message_description": "One moment, I'm registering the patient.",
                "timeout_ms": 30000
            },
            {
                "type": "custom",
                "name": "inform_patient",
                "description": "Your job is to collect the following information from the user one by one:name, date of birth, contact number and send it to inform endpoint in the backend.",
                "url": f"{NGROK_URL}/inform",
                "method": "POST",
                "query_params": {},
                "parameters": {
                    "type": "object",
                    "properties": {
                    "contact": {
                        "type": "string",
                        "description": "Phone number of the patient."
                    },
                    "name": {
                        "type": "string",
                        "description": "Patient name."
                    },
                    "birthdate": {
                        "type": "string",
                        "description": "Birthdate in YYYY-MM-DD format."
                    }
                    },
                    "required": ["contact", "name", "birthdate"]
                },
                "response_variables": {
                    "patient_id": "patient_id"
                },
                "speak_during_execution": True,
                "execution_message_description": "Say something like: 'Let me verify your details in the system.'",
                "speak_after_execution": True
            },
            {
                "type": "custom",
                "name": "fetch_appointment",
                "description": "Your job is to collect the contact number of the user and send it to appoint endpoint in the backend",
                "url": f"{NGROK_URL}/appoint",
                "method": "POST",
                "query_params": {
                },
                "parameters": {
                    "type": "object",
                    "properties": {
                    "contact": {
                        "type": "string",
                        "description": "The patient's contact phone number."
                    },
                    "patient_id": {
                        "type": "string",
                        "description": "patient id of the patient."
                    }
                    },
                    "required": ["patient_id"]
                },
                "response_variables": {
                    "appointment_id": "appointment_id"
                },
                "speak_during_execution": True,
                "execution_message_description": "Say something like: 'Let me check your appointment details.'",
                "speak_after_execution": True
            }
        ]
    }

    return llm_config

def create_retell_llm():
    """
    Create a new Retell LLM Response Engine and return the llm_id.

    :param api_key: Your Retell API key.
    :return: The llm_id string of the created LLM engine.
    """ 
    config = get_llm_config()
    # print(inspect.signature(client.llm.create))
    print("Creating Retell LLM with config:", config)
    try:
        # The SDK expects parameters under the correct field; here "create" probably expects the full config
        response = client.llm.create(**config)  # adapt if method signature differs
        llm_id = response.llm_id
        print(f"Successfully created Retell LLM with id: {llm_id}")
        return llm_id
    except APIError as e:
        print(f"Error creating Retell LLM: {e.status_code} – {e.response}")
        raise


def create_agent(agent_name: str = None):
    llm_id=create_retell_llm()
    voice_id=os.getenv("voice_id")
    try:
        params = {
            "response_engine": {
                "llm_id": llm_id,
                "type": "retell-llm"
            },
            "voice_id": voice_id
        }
        if agent_name:
            params["agent_name"] = agent_name

        # Create the agent
        response = client.agent.create(**params)
        agent_id = response.agent_id
        print(f"Successfully created agent with id: {agent_id}")
        return agent_id

    except APIError as e:
        print(f"Error creating agent: {e.status_code} – {e.response}")
        raise


# response=create_retell_llm("key_a2d78dea32ac8e54de2d08a38b2d")

    