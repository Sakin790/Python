from google.adk.agents.llm_agent import Agent




def get(topic:str)->dict:
    """return short note aboout given topic"""
    return{
        "topic":topic,
        "status":"ready",
    }

root_agent = Agent(
    model='gemini-3.5-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
    tools=[get],
)
