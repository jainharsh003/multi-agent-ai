from langgraph.graph import END, START, StateGraph

from app.agents.config_agent import config_agent
from app.agents.healing_agent import healing_agent
from app.agents.lineage_agent import lineage_agent
from app.agents.orchestrator_agent import orchestrator_agent
from app.agents.validation_agent import validation_agent
from app.graph.state import AgentState

from app.agents.conversational_agent import conversational_agent
from app.graph.node_wrapper import execute_node
from app.services.response_service import (
    ResponseService,
)

def route_from_orchestrator(
    state: AgentState,
) -> str:

    return state["next_agent"]


def build_graph():

    graph = StateGraph(AgentState)

    # ------------------------------------------------------
    # Nodes
    # ------------------------------------------------------

    graph.add_node(
    "conversational",
    run_conversational,
)

    graph.add_node(
        "orchestrator",
        run_orchestrator,
    )

    graph.add_node(
        "config",
        run_config,
    )

    graph.add_node(
        "validation",
        run_validation,
    )

    graph.add_node(
        "healing",
        run_healing,
    )

    graph.add_node(
        "lineage",
        run_lineage,
    )

    graph.add_node(
    "final_response",
    final_response_node,
    )

    # ------------------------------------------------------
    # Entry
    # ------------------------------------------------------

    graph.add_edge(
    START,
    "conversational",
    )

    graph.add_edge(
        "conversational",
        "orchestrator",
    )

    # ------------------------------------------------------
    # Orchestrator routing
    # ------------------------------------------------------

    graph.add_conditional_edges(
        "orchestrator",
        route_from_orchestrator,
        {
            "config": "config",
            "validation": "validation",
            "healing": "healing",
            "lineage": "lineage",
            "complete": "final_response",
            "escalate": END,
        },
    )

    # ------------------------------------------------------
    # Agents return control to orchestrator
    # ------------------------------------------------------

    graph.add_edge(
        "config",
        "orchestrator",
    )

    graph.add_edge(
        "validation",
        "orchestrator",
    )

    graph.add_edge(
        "healing",
        "orchestrator",
    )

    graph.add_edge(
        "lineage",
        "orchestrator",
    )

    graph.add_edge(
        "final_response",
        END,
    )

    return graph.compile()

def run_conversational(
    state: AgentState,
):

    return execute_node(
        "conversational_agent",
        conversational_agent,
        state,
    )


def run_orchestrator(
    state: AgentState,
):

    return execute_node(
        "orchestrator_agent",
        orchestrator_agent,
        state,
    )


def run_config(
    state: AgentState,
):

    return execute_node(
        "config_agent",
        config_agent,
        state,
    )


def run_validation(
    state: AgentState,
):

    return execute_node(
        "validation_agent",
        validation_agent,
        state,
    )


def run_healing(
    state: AgentState,
):

    return execute_node(
        "healing_agent",
        healing_agent,
        state,
    )


def run_lineage(
    state: AgentState,
):

    return execute_node(
        "lineage_agent",
        lineage_agent,
        state,
    )


def final_response_node(
    state: AgentState,
) -> dict:

    service = ResponseService()

    response = service.build_response(
        state
    )

    return {
        "final_response": response,
    }