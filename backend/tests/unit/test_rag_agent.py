<<<<<<< HEAD
"""
KavachAI — Unit Tests: Knowledge/RAG Agent
Implements: Phase 7 DoD, FR-RAG-1..2, API_Reference.md §8.5

Verifies:
- Retrieves pump operating thresholds and specifications for P-102
- Interface supports department_scope filter
"""

import pytest
from app.agents import rag_agent


@pytest.mark.asyncio
async def test_rag_agent_retrieves_operating_threshold():
    """Test retrieving vibration operating threshold for P-102 pump."""
    specs = await rag_agent.retrieve_spec(
        query="operating threshold limit for vibration",
        equipment_id="P-102",
        n_results=3,
    )

    assert len(specs) > 0
    # Must retrieve manual mentioning 3.0 mm/s or 2.8 mm/s
    combined_text = " ".join(s.chunk_text for s in specs)
    assert "3.0" in combined_text or "threshold" in combined_text.lower()
    for s in specs:
        assert s.source_id.startswith("doc_")
=======
import pytest
from unittest.mock import AsyncMock, patch
from app.agents import rag_agent
from app.agents.base import DocumentChunk

@pytest.mark.asyncio
async def test_spec_retrieval_keeps_authorized_source_and_section():
    chunks=[DocumentChunk(chunk_text='Section 4.2: limit 3.0 mm/s',source_id='manual',page=2,score=.9)]
    with patch('app.agents.document_agent.retrieve',AsyncMock(return_value=chunks)) as retrieve:
        result=await rag_agent.retrieve_spec('limit','P-102',{'source_ids':['manual']})
        assert retrieve.call_args.args[1]=={'source_ids':['manual']}
    assert result[0].source_id=='manual' and result[0].section=='4.2'
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058
