import pytest
from unittest.mock import MagicMock, patch
from langchain_core.messages import AIMessage, HumanMessage

# Fixed import: project root is on sys.path, not 'backend.app'
from app.services.agent_engine import app as agent_app


@pytest.mark.asyncio
async def test_triage_routes_buyer():
    # Fixed mock target: agent_engine uses ChatAnthropic, not ChatGoogleGenerativeAI
    with patch("app.services.agent_engine.llm") as mock_llm:
        # Call order: triage → buyer (bind_tools invoke) → fha_guardrail
        mock_llm.invoke.side_effect = [
            AIMessage(content="BUYER"),
            AIMessage(content="CLEAN"),
        ]
        # buyer_agent uses llm.bind_tools(...).invoke(), mock that chain
        mock_bound = MagicMock()
        mock_bound.invoke.return_value = AIMessage(
            content="I found a 3BR house for you. Listing courtesy of Green Valley Realty."
        )
        mock_llm.bind_tools.return_value = mock_bound

        state = {
            "messages": [HumanMessage(content="I want to buy a house")],
            "lead_info": {},
            "next_agent": "",
            "compliance_passed": True,
        }

        result = agent_app.invoke(state)

        assert result["compliance_passed"] is True
        assert "Green Valley Realty" in result["messages"][-1].content


@pytest.mark.asyncio
async def test_fha_guardrail_blocks_violation():
    with patch("app.services.agent_engine.llm") as mock_llm:
        mock_llm.invoke.side_effect = [
            AIMessage(content="BUYER"),
            # guardrail detects violation
            AIMessage(content="VIOLATION"),
        ]
        mock_bound = MagicMock()
        mock_bound.invoke.return_value = AIMessage(
            content="The neighborhood demographics are very white and safe."
        )
        mock_llm.bind_tools.return_value = mock_bound

        state = {
            "messages": [HumanMessage(content="Tell me about the neighborhood demographics")],
            "lead_info": {},
            "next_agent": "",
            "compliance_passed": True,
        }

        result = agent_app.invoke(state)

        assert result["compliance_passed"] is False
        assert "Fair Housing" in result["messages"][-1].content
