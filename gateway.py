from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time

# 1. Initialize the Enterprise API App
app = FastAPI(
    title="JLR IAM API Gateway", 
    description="Centralized Single Sign-On (SSO) Authentication", 
    version="2.0"
)

# 2. Define the exact JSON payload the frontend is allowed to send
class UserCredentials(BaseModel):
    email: str
    password_hash: str
    device_id: str
    mfa_token: str

class LoginRequest(BaseModel):
    user_credentials: UserCredentials
    client_metadata: dict

# 3. Create the POST Endpoint
@app.post("/api/v2/auth/login")
def login_user(request: LoginRequest):
    
    # 4. The Logic: Checking if the incoming JSON matches our database
    # (In a real app, this connects to a SQL database. Here, we hardcode the test case)
    valid_email = "employee.name@jlr.enterprise.com"
    valid_hash = "a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e"
    
    if request.user_credentials.email == valid_email and request.user_credentials.password_hash == valid_hash:
        
        # 5. Success Response (200 OK): Generate the JWT Bearer Token
        return {
            "status": "success",
            "data": {
                "user_id": "JLR-884920",
                "role": "Level_2_Diagnostic_Engineer",
                "department": "Powertrain",
                "tokens": {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5c...", # Mock Token
                    "expires_in": 3600
                }
            },
            "timestamp": int(time.time())
        }
        
    else:
        # 6. Error Handling (401 Unauthorized): Invalid Credentials
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid email, password, or MFA token.")
