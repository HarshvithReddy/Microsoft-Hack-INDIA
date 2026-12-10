<<<<<<< HEAD
"""
KavachAI — Unit Tests: Vision/P&ID Agent
Implements: Phase 6 DoD, FR-VIS-1..3, Decision Q5 (NetworkX Graph Fallback)

Verifies:
- P-102 returns found: True, connections: ["T-101", "V-204"]
- P-102 connection chain returns ["T-101", "P-102", "V-204", "R-101"]
- Non-existent equipment returns found: False gracefully without throwing
"""

import pytest
from app.agents import vision_agent


@pytest.mark.asyncio
async def test_vision_agent_p102_connections():
    """Test P-102 connectivity per FR-VIS-1/2."""
    result = await vision_agent.analyze_pid(pid_source_id="pid_demo", equipment_id="P-102")

    assert result.found is True
    assert set(result.connections) == {"T-101", "V-204"}
    assert result.confidence >= 0.9


@pytest.mark.asyncio
async def test_vision_agent_connection_chain():
    """Test full linear process chain for P-102."""
    chain = await vision_agent.get_connection_chain("P-102")
    assert chain == ["T-101", "P-102", "V-204", "R-101"]


@pytest.mark.asyncio
async def test_vision_agent_graceful_degradation():
    """Test unrecognized equipment returns found: False per FR-VIS-3."""
    result = await vision_agent.analyze_pid(pid_source_id="pid_demo", equipment_id="UNKNOWN_EQUIP")

    assert result.found is False
    assert result.connections == []
    assert result.confidence == 0.0
=======
import pytest
from unittest.mock import patch, AsyncMock
from app.agents import vision_agent

@pytest.mark.asyncio
async def test_missing_image_never_uses_demo_graph():
    with patch.object(vision_agent.object_store,'get_raw_file',return_value=None):
        result=await vision_agent.analyze_pid('missing','P-102')
    assert result.found is False and result.confidence==0

@pytest.mark.asyncio
async def test_vision_reads_later_pdf_pages():
    with patch.object(vision_agent.object_store,'get_raw_file',return_value=(b'pdf','drawing.pdf')), patch.object(vision_agent.object_store,'get_page_count',return_value=2), patch.object(vision_agent.object_store,'get_file_page',return_value=b'image'), patch.object(vision_agent.model_router,'generate_vision',AsyncMock(side_effect=['{"found":false}','{"found":true,"connections":["B"],"confidence":0.8}'])) as generate:
        result=await vision_agent.analyze_pid('source','A')
    assert generate.call_count==2 and result.found and 'Page 2' in result.visual_description

@pytest.mark.asyncio
async def test_invalid_visual_bounds_rejected():
    with patch.object(vision_agent.object_store,'get_raw_file',return_value=(b'image','drawing.png')), patch.object(vision_agent.model_router,'generate_vision',AsyncMock(return_value='{"found":true,"bounding_box":[-1,0,10,20]}')):
        with pytest.raises(ValueError): await vision_agent.analyze_pid('source','A')
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058
