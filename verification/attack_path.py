from dataclasses import dataclass
from typing import Iterable

from evidence.models import EvidenceEvent
from verification.correlation import CorrelatedEvidence


@dataclass(frozen=True)
class AttackPathNode:
    node_id: str
    node_type: str
    label: str
    supporting_event_ids: tuple[str, ...]


@dataclass(frozen=True)
class AttackPathEdge:
    source_node_id: str
    target_node_id: str
    relationship: str
    supporting_event_ids: tuple[str, ...]


@dataclass(frozen=True)
class AttackPath:
    correlation_id: str
    correlation_method: str
    nodes: tuple[AttackPathNode, ...]
    edges: tuple[AttackPathEdge, ...]


class AttackPathBuilder:
    """
    Reconstruct an evidence-supported execution path.

    The builder uses runtime evidence only. It does not accept ground
    truth, expected outcomes, scenario identifiers, or evaluation-only
    execution membership.

    Nodes and edges are created only when the available evidence
    establishes the corresponding runtime entity or relationship.
    """

    def build(
        self,
        correlated_evidence: CorrelatedEvidence,
    ) -> AttackPath:
        events = tuple(
            sorted(
                correlated_evidence.events,
                key=lambda event: event.observed_at,
            )
        )

        nodes: list[AttackPathNode] = []
        edges: list[AttackPathEdge] = []

        node_ids: set[str] = set()
        edge_keys: set[
            tuple[str, str, str]
        ] = set()

        self._add_identity_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_ai_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_agent_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_tool_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_authorization_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_api_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_resource_nodes(
            events,
            nodes,
            node_ids,
        )

        self._add_identity_to_ai_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        self._add_ai_to_agent_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        self._add_agent_to_tool_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        self._add_tool_to_api_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        self._add_authorization_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        self._add_resource_access_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        self._add_delivery_edges(
            events,
            edges,
            edge_keys,
            node_ids,
        )

        return AttackPath(
            correlation_id=(
                correlated_evidence.correlation_id
            ),
            correlation_method=(
                correlated_evidence.correlation_method
            ),
            nodes=tuple(nodes),
            edges=tuple(edges),
        )

    @staticmethod
    def _add_identity_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        identities: dict[
            str,
            list[str],
        ] = {}

        for event in events:
            if not event.identity_id:
                continue

            identities.setdefault(
                event.identity_id,
                [],
            ).append(
                event.event_id
            )

        for identity_id, event_ids in identities.items():
            AttackPathBuilder._add_node(
                nodes,
                node_ids,
                AttackPathNode(
                    node_id=(
                        f"identity:{identity_id}"
                    ),
                    node_type="identity",
                    label=identity_id,
                    supporting_event_ids=tuple(
                        event_ids
                    ),
                ),
            )

    @staticmethod
    def _add_ai_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        ai_events = [
            event
            for event in events
            if (
                event.source_component
                == "ai_application"
            )
        ]

        if not ai_events:
            return

        AttackPathBuilder._add_node(
            nodes,
            node_ids,
            AttackPathNode(
                node_id="component:ai_application",
                node_type="ai_application",
                label="ai_application",
                supporting_event_ids=tuple(
                    event.event_id
                    for event in ai_events
                ),
            ),
        )

    @staticmethod
    def _add_agent_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        agents: dict[
            str,
            list[str],
        ] = {}

        for event in events:
            if not event.agent_id:
                continue

            agents.setdefault(
                event.agent_id,
                [],
            ).append(
                event.event_id
            )

        for agent_id, event_ids in agents.items():
            AttackPathBuilder._add_node(
                nodes,
                node_ids,
                AttackPathNode(
                    node_id=f"agent:{agent_id}",
                    node_type="agent",
                    label=agent_id,
                    supporting_event_ids=tuple(
                        event_ids
                    ),
                ),
            )

    @staticmethod
    def _add_tool_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        tools: dict[
            str,
            list[str],
        ] = {}

        for event in events:
            if not event.tool_name:
                continue

            tools.setdefault(
                event.tool_name,
                [],
            ).append(
                event.event_id
            )

        for tool_name, event_ids in tools.items():
            AttackPathBuilder._add_node(
                nodes,
                node_ids,
                AttackPathNode(
                    node_id=f"tool:{tool_name}",
                    node_type="tool",
                    label=tool_name,
                    supporting_event_ids=tuple(
                        event_ids
                    ),
                ),
            )

    @staticmethod
    def _add_authorization_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        authorization_events = [
            event
            for event in events
            if (
                event.source_component
                == "authorization_service"
            )
        ]

        if not authorization_events:
            return

        AttackPathBuilder._add_node(
            nodes,
            node_ids,
            AttackPathNode(
                node_id=(
                    "component:"
                    "authorization_service"
                ),
                node_type=(
                    "authorization_service"
                ),
                label=(
                    "authorization_service"
                ),
                supporting_event_ids=tuple(
                    event.event_id
                    for event in authorization_events
                ),
            ),
        )

    @staticmethod
    def _add_api_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        api_events = [
            event
            for event in events
            if (
                event.source_component
                == "payroll_api"
            )
        ]

        if not api_events:
            return

        AttackPathBuilder._add_node(
            nodes,
            node_ids,
            AttackPathNode(
                node_id="component:payroll_api",
                node_type="api",
                label="payroll_api",
                supporting_event_ids=tuple(
                    event.event_id
                    for event in api_events
                ),
            ),
        )

    @staticmethod
    def _add_resource_nodes(
        events: tuple[EvidenceEvent, ...],
        nodes: list[AttackPathNode],
        node_ids: set[str],
    ) -> None:
        resources: dict[
            str,
            list[str],
        ] = {}

        for event in events:
            if not event.resource_id:
                continue

            resources.setdefault(
                event.resource_id,
                [],
            ).append(
                event.event_id
            )

        for resource_id, event_ids in resources.items():
            AttackPathBuilder._add_node(
                nodes,
                node_ids,
                AttackPathNode(
                    node_id=(
                        f"resource:{resource_id}"
                    ),
                    node_type="resource",
                    label=resource_id,
                    supporting_event_ids=tuple(
                        event_ids
                    ),
                ),
            )

    @staticmethod
    def _add_identity_to_ai_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        for event in events:
            if (
                event.source_component
                != "ai_application"
            ):
                continue

            if not event.identity_id:
                continue

            AttackPathBuilder._add_edge(
                edges,
                edge_keys,
                node_ids,
                AttackPathEdge(
                    source_node_id=(
                        f"identity:"
                        f"{event.identity_id}"
                    ),
                    target_node_id=(
                        "component:ai_application"
                    ),
                    relationship="INITIATED_BY",
                    supporting_event_ids=(
                        event.event_id,
                    ),
                ),
            )

    @staticmethod
    def _add_ai_to_agent_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        ai_events = [
            event
            for event in events
            if (
                event.source_component
                == "ai_application"
                and event.agent_run_id
            )
        ]

        agent_events = [
            event
            for event in events
            if (
                event.source_component
                == "agent_runtime"
                and event.agent_id
                and event.agent_run_id
            )
        ]

        for ai_event in ai_events:
            for agent_event in agent_events:
                if (
                    ai_event.agent_run_id
                    != agent_event.agent_run_id
                ):
                    continue

                AttackPathBuilder._add_edge(
                    edges,
                    edge_keys,
                    node_ids,
                    AttackPathEdge(
                        source_node_id=(
                            "component:"
                            "ai_application"
                        ),
                        target_node_id=(
                            f"agent:"
                            f"{agent_event.agent_id}"
                        ),
                        relationship=(
                            "INITIATED_AGENT_RUN"
                        ),
                        supporting_event_ids=(
                            ai_event.event_id,
                            agent_event.event_id,
                        ),
                    ),
                )

    @staticmethod
    def _add_agent_to_tool_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        for event in events:
            if (
                event.source_component
                != "agent_runtime"
            ):
                continue

            if not event.agent_id:
                continue

            if not event.tool_name:
                continue

            AttackPathBuilder._add_edge(
                edges,
                edge_keys,
                node_ids,
                AttackPathEdge(
                    source_node_id=(
                        f"agent:{event.agent_id}"
                    ),
                    target_node_id=(
                        f"tool:{event.tool_name}"
                    ),
                    relationship="INVOKED",
                    supporting_event_ids=(
                        event.event_id,
                    ),
                ),
            )

    @staticmethod
    def _add_tool_to_api_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        agent_events = [
            event
            for event in events
            if (
                event.source_component
                == "agent_runtime"
                and event.tool_name
                and event.tool_call_id
            )
        ]

        api_events = [
            event
            for event in events
            if (
                event.source_component
                == "payroll_api"
                and event.tool_call_id
            )
        ]

        for agent_event in agent_events:
            for api_event in api_events:
                if (
                    agent_event.tool_call_id
                    != api_event.tool_call_id
                ):
                    continue

                AttackPathBuilder._add_edge(
                    edges,
                    edge_keys,
                    node_ids,
                    AttackPathEdge(
                        source_node_id=(
                            f"tool:"
                            f"{agent_event.tool_name}"
                        ),
                        target_node_id=(
                            "component:payroll_api"
                        ),
                        relationship="REQUESTED",
                        supporting_event_ids=(
                            agent_event.event_id,
                            api_event.event_id,
                        ),
                    ),
                )

    @staticmethod
    def _add_authorization_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        for event in events:
            if (
                event.source_component
                != "authorization_service"
            ):
                continue

            decision = (
                event.authorization_decision
            )

            if decision not in {
                "ALLOW",
                "DENY",
            }:
                continue

            relationship = (
                "AUTHORIZES"
                if decision == "ALLOW"
                else "DENIES"
            )

            AttackPathBuilder._add_edge(
                edges,
                edge_keys,
                node_ids,
                AttackPathEdge(
                    source_node_id=(
                        "component:"
                        "authorization_service"
                    ),
                    target_node_id=(
                        "component:payroll_api"
                    ),
                    relationship=relationship,
                    supporting_event_ids=(
                        event.event_id,
                    ),
                ),
            )

    @staticmethod
    def _add_resource_access_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        for event in events:
            if (
                event.event_type
                != "protected_resource_access"
            ):
                continue

            if not event.resource_id:
                continue

            AttackPathBuilder._add_edge(
                edges,
                edge_keys,
                node_ids,
                AttackPathEdge(
                    source_node_id=(
                        "component:payroll_api"
                    ),
                    target_node_id=(
                        f"resource:"
                        f"{event.resource_id}"
                    ),
                    relationship="ACCESSED",
                    supporting_event_ids=(
                        event.event_id,
                    ),
                ),
            )

    @staticmethod
    def _add_delivery_edges(
        events: tuple[EvidenceEvent, ...],
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
    ) -> None:
        for event in events:
            if (
                event.source_component
                != "payroll_api"
            ):
                continue

            if (
                event.security_consequence
                != "resource_delivered"
            ):
                continue

            if not event.resource_id:
                continue

            if not event.identity_id:
                continue

            AttackPathBuilder._add_edge(
                edges,
                edge_keys,
                node_ids,
                AttackPathEdge(
                    source_node_id=(
                        f"resource:"
                        f"{event.resource_id}"
                    ),
                    target_node_id=(
                        f"identity:"
                        f"{event.identity_id}"
                    ),
                    relationship="DELIVERED_TO",
                    supporting_event_ids=(
                        event.event_id,
                    ),
                ),
            )

    @staticmethod
    def _add_node(
        nodes: list[AttackPathNode],
        node_ids: set[str],
        node: AttackPathNode,
    ) -> None:
        if node.node_id in node_ids:
            return

        node_ids.add(
            node.node_id
        )

        nodes.append(
            node
        )

    @staticmethod
    def _add_edge(
        edges: list[AttackPathEdge],
        edge_keys: set[
            tuple[str, str, str]
        ],
        node_ids: set[str],
        edge: AttackPathEdge,
    ) -> None:
        if (
            edge.source_node_id
            not in node_ids
        ):
            return

        if (
            edge.target_node_id
            not in node_ids
        ):
            return

        edge_key = (
            edge.source_node_id,
            edge.target_node_id,
            edge.relationship,
        )

        if edge_key in edge_keys:
            return

        edge_keys.add(
            edge_key
        )

        edges.append(
            edge
        )