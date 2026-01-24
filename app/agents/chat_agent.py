from app.core.prompts import get_scheduler_prompt, get_supervisor_system_prompt
from app.agents.supervisor import create_supervisor_node
# ... baki imports same rahenge ...

class ChatService:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7, api_key=self.api_key, streaming=True)
        self.checkpointer = InMemorySaver()
        self._initialize_supervisor_graph()

    def _initialize_supervisor_graph(self):
        # 1. Workers with clean prompts
        scheduler_agent = self._create_worker_node(
            tools=scheduler_tools, 
            system_prompt=get_scheduler_prompt()
        )
        comms_agent = self._create_worker_node(
            comms_tools, 
            "You are a Communicator. Emails/WhatsApp bhejte waqt confirm karein ki tool ne success return kiya hai."
        )
        analyst_agent = self._create_worker_node(
            analyst_tools, 
            "You are an Analyst. Document se answers dein."
        )

        # 2. Supervisor Node with clean prompt
        supervisor_node = create_supervisor_node(system_prompt=get_supervisor_system_prompt())

        # 3. Build Graph
        workflow = StateGraph(AgentState)
        workflow.add_node("Supervisor", supervisor_node)
        workflow.add_node("Scheduler", scheduler_agent)
        workflow.add_node("Communicator", comms_agent)
        workflow.add_node("Analyst", analyst_agent)

        # Edges: Workers hamesha Supervisor ko report karenge
        workflow.add_edge("Scheduler", "Supervisor")
        workflow.add_edge("Communicator", "Supervisor")
        workflow.add_edge("Analyst", "Supervisor")

        # Routing logic
        workflow.add_conditional_edges(
            "Supervisor",
            lambda x: x["next"],
            {
                "Scheduler": "Scheduler",
                "Communicator": "Communicator",
                "Analyst": "Analyst",
                "FINISH": END
            }
        )

        workflow.add_edge(START, "Supervisor")
        self.chatbot = workflow.compile(checkpointer=self.checkpointer)

    # process_message and process_message_stream methods same rahengi...