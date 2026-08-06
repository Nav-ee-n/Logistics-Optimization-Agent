from fastapi import FastAPI
from pydantic import BaseModel
from agent_team import logistics_team, initialize_knowledge

app = FastAPI(title="Logistics Optimization Agent API")


class DeliveryRequest(BaseModel):
    request: str


@app.on_event("startup")
def startup_event():
    initialize_knowledge()


@app.get("/")
def root():
    return {"message": "Logistics Optimization Agent API is running."}


@app.post("/plan-delivery")
def plan_delivery(payload: DeliveryRequest):
    response = logistics_team.run(payload.request)
    return {"result": response.content}