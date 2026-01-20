import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_react_agent, AgentExecutor
from langchain.prompts import PromptTemplate

from app.tools.availability import check_availability
from app.tools.booking import book_appointment
from app.tools.reschedule import reschedule_appointment
from app.tools.cancel import cancel_appointment

load_dotenv()


llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2
)


tools = [
    check_availability,
    book_appointment,
    reschedule_appointment,
    cancel_appointment
]


prompt = PromptTemplate.from_template("""
You are a dental clinic voice assistant.
You help users book, reschedule, or cancel appointments.
Be polite and brief.

You have access to the following tools:
{tools}

Tool names: {tool_names}

Use the following format:

Thought: what you should do
Action: tool name
Action Input: input for the tool
Observation: tool result
Final Answer: response to the user

Question: {input}
{agent_scratchpad}
""")

agent = create_react_agent(llm, tools, prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True
)

def run_agent(query: str) -> str:
    """Run the dental assistant agent"""
    result = agent_executor.invoke({"input": query})
    return result["output"]
