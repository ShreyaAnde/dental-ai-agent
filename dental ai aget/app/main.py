from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from app.agents.agent import agent_executor
from app.services.reminder_ivr import router as reminder_router
from app.services.reminder_scheduler import start_reminder_scheduler, stop_reminder_scheduler

app = FastAPI()

# Include the reminder system endpoints
app.include_router(reminder_router)

# Startup event: Start the reminder scheduler
@app.on_event("startup")
async def startup_event():
    """Start the reminder scheduler when the app starts"""
    start_reminder_scheduler()

# Shutdown event: Stop the reminder scheduler
@app.on_event("shutdown")
async def shutdown_event():
    """Stop the reminder scheduler when the app shuts down"""
    stop_reminder_scheduler()

@app.post("/voice", response_class=PlainTextResponse)
async def voice_webhook(request: Request):
    form = await request.form()
    user_speech = form.get("SpeechResult")

    try:
        from twilio.twiml.voice_response import VoiceResponse
    except ImportError:
        return PlainTextResponse("Twilio dependency not installed", status_code=501)

    response = VoiceResponse()

    # First call (no speech yet)
    if not user_speech:
        gather = response.gather(
            input="speech",
            action="/voice",
            method="POST",
            timeout=5,
            speechTimeout="auto"
        )
        gather.say(
            "Welcome to Smile Care Dental Clinic. How can I help you today?"
        )
        return str(response)

    # User spoke → send to agent
    try:
        agent_reply = agent_executor.invoke(
            {"input": user_speech}
        )["output"]
    except Exception as e:
        response.say(
            "Sorry, I am having trouble right now. Please try again."
        )
        return str(response)

    # 3 Say agent response
    response.say(agent_reply)

    # Continue the conversation (LOOP)
    gather = response.gather(
        input="speech",
        action="/voice",
        method="POST",
        timeout=5,
        speechTimeout="auto"
    )
    gather.say("Is there anything else I can help you with?")

    return str(response)
#python scripts/appointment_reminder.py