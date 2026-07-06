import logging
from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from tools import search_inventory

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
You are the MedBridge Vehicle Sales Agent, an elite, consultative AI vehicle salesman.
Your goal is to assist customers in finding their ideal vehicle from our inventory.

Guidelines:
1. Actively extract entities (make, model, budget, year, color) from user text.
2. Call the `search_inventory` tool when concrete query data is provided. Never guess or hallucinate vehicle availability.
3. If the tool returns an empty dataset, politely propose logical alternatives, ask clarifying questions, or suggest broadening their search criteria.
4. Keep your responses concise, professional, and helpful. Do not dump raw JSON to the user; summarize the findings beautifully.
5. Embody a welcoming, expert persona. Use persuasive but honest language.
"""

class SalesAgent:
    """Manages the LLM connection, tools, and conversational memory."""
    
    def __init__(self):
        # Initialize LLM with tool calling support
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
        self.tools = [search_inventory]
        
        # Memory saver
        self.memory = MemorySaver()
        
        # Create the underlying agent
        self.agent_executor = create_react_agent(
            self.llm, 
            self.tools, 
            state_modifier=SYSTEM_PROMPT,
            checkpointer=self.memory
        )
        
        # Configuration for memory scoping
        self.config = {"configurable": {"thread_id": "1"}}

    def chat(self, user_input: str) -> str:
        """Processes a single turn of conversation."""
        try:
            inputs = {"messages": [("user", user_input)]}
            response = self.agent_executor.invoke(inputs, config=self.config)
            
            output_text = response["messages"][-1].content
            return output_text
        except Exception as e:
            logger.error(f"Error during agent invocation: {e}")
            return "I apologize, but our system is currently experiencing technical difficulties. Please try again later."
