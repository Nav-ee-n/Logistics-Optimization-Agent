from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.groq import Groq
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.sentence_transformer import SentenceTransformerEmbedder
from agno.vectordb.chroma import ChromaDb
from agno.db.sqlite import SqliteDb
from route_solver import solve_route

load_dotenv()

LOCATION_NAMES = ["Depot", "A", "B", "C", "D"]
DISTANCE_MATRIX = [
    [0, 10, 15, 20, 25],
    [10, 0, 35, 25, 30],
    [15, 35, 0, 30, 20],
    [20, 25, 30, 0, 15],
    [25, 30, 20, 15, 0],
]

INVENTORY = {"A": 4, "B": 6, "C": 3, "D": 5}
VAN_CAPACITY = 15


def calculate_route(num_vehicles: int = 1) -> str:
    """Calculates the optimal delivery route using known stops and distances."""
    routes = solve_route(DISTANCE_MATRIX, num_vehicles=num_vehicles)
    if not routes:
        return "No feasible route found."
    result = []
    for i, route in enumerate(routes):
        names = [LOCATION_NAMES[idx] for idx in route]
        result.append(f"Vehicle {i + 1}: {' -> '.join(names)}")
    return "\n".join(result)


def check_inventory() -> str:
    """Checks package counts for each delivery stop against van capacity."""
    total = sum(INVENTORY.values())
    breakdown = ", ".join(f"{loc}: {count}" for loc, count in INVENTORY.items())
    status = "within" if total <= VAN_CAPACITY else "EXCEEDS"
    return (
        f"Package breakdown -> {breakdown}. Total: {total} packages. "
        f"Van capacity: {VAN_CAPACITY}. Status: {status} capacity."
    )


def draft_notification(message: str = "") -> str:
    """
    Formats a customer-facing delivery notification.
    Pass the drafted notification text as the 'message' argument.
    """
    if not message:
        message = (
            "Hello! Your delivery is scheduled today. "
            "Our driver will aim to reach your area within your preferred window."
        )
    return f"[Customer Notification]\n{message}"

knowledge = Knowledge(
    name="Logistics Knowledge",
    vector_db=ChromaDb(
        collection="logistics_knowledge",
        path="./chroma_data",
        persistent_client=True,
        embedder=SentenceTransformerEmbedder(id="all-MiniLM-L6-v2"),
    ),
)

db = SqliteDb(db_file="logistics.db")
MODEL_ID = "openai/gpt-oss-20b"

route_planner = Agent(
    name="RoutePlanner",
    role="Plans the optimal delivery route using the calculate_route tool.",
    model=Groq(id=MODEL_ID),
    tools=[calculate_route],
)

inventory_checker = Agent(
    name="InventoryChecker",
    role="Checks package counts against van capacity using the check_inventory tool.",
    model=Groq(id=MODEL_ID),
    tools=[check_inventory],
)

customer_notifier = Agent(
    name="CustomerNotifier",
    role="Drafts a customer-facing delivery notification using the draft_notification tool.",
    model=Groq(id=MODEL_ID),
    tools=[draft_notification],
)

logistics_team = Team(
    name="LogisticsTeam",
    model=Groq(id=MODEL_ID),
    members=[route_planner, inventory_checker, customer_notifier],
    knowledge=knowledge,
    search_knowledge=True,
    db=db,
    instructions=(
        "You are the lead coordinator for a logistics team. "
        "Delegate route planning to RoutePlanner, capacity checks to InventoryChecker, "
        "and customer messaging to CustomerNotifier. "
        "Call each tool with NO arguments — they use internal data already. "
        "Report the EXACT numbers and status returned by each tool — do not estimate or invent figures. "
        "Combine their outputs into one clear final summary for the user."
    ),
    markdown=True,
)

if __name__ == "__main__":
    knowledge.add_content(path="knowledge.txt")
    logistics_team.print_response(
        "Plan the delivery route for locations A, B, C, D using 1 vehicle, "
        "confirm we're within capacity, and draft a customer notification.",
        stream=True,
    )