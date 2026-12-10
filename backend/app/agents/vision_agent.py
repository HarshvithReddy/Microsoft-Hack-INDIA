<<<<<<< HEAD
"""
KavachAI — Vision/P&ID Agent (Pre-Computed Graph Fallback)
Implements: FR-VIS-1 (locate equipment in P&ID),
            FR-VIS-2 (connectivity list),
            FR-VIS-3 (graceful degradation if not found)

Contract (API_Reference.md §8.4):
    analyze_pid(pid_source_id: str, equipment_id: str)
        -> {found: bool, connections: [str], confidence: float}

Decision Q5: Uses pre-computed NetworkX graph, NOT a live VLM.
The contract is identical — swapping in a real VLM later is zero-change.
"""

from app.agents.base import VisionAnalysisResult
from app.db.graph_store import graph_store


async def analyze_pid(
    pid_source_id: str,
    equipment_id: str,
) -> VisionAnalysisResult:
    """
    Identify equipment and its connections in the P&ID.
    Implements: FR-VIS-1, FR-VIS-2, FR-VIS-3

    Pre-computed fallback: reads from the NetworkX graph store
    instead of running a VLM on the actual P&ID image.

    Args:
        pid_source_id: source_id of the P&ID drawing (acknowledged but not used
                       in the pre-computed fallback — would be used by a live VLM)
        equipment_id: the equipment to find (e.g., "P-102")

    Returns:
        VisionAnalysisResult with found, connections, confidence
    """
    # FR-VIS-1: Check if equipment exists in the graph
    if not graph_store.equipment_exists(equipment_id):
        # FR-VIS-3: Report inability rather than guessing
        return VisionAnalysisResult(
            found=False,
            connections=[],
            confidence=0.0,
        )

    # FR-VIS-2: Get connectivity list
    connections = graph_store.get_connections(equipment_id)

    # Pre-computed graph: confidence is high (it's deterministic)
    return VisionAnalysisResult(
        found=True,
        connections=connections,
        confidence=0.95,  # High confidence for pre-computed data
    )


async def get_connection_chain(equipment_id: str) -> list[str]:
    """
    Get the full linear chain containing this equipment.
    Used for the pid_relationship field in the report.

    Returns:
        e.g., ["T-101", "P-102", "V-204", "R-101"]
    """
    return graph_store.get_connection_chain(equipment_id)
=======
"""Image-grounded inspection; curated graph entries are never image observations."""
import json
from app.agents.base import VisionAnalysisResult
from app.db.object_store import object_store
from app.orchestrator.model_router import model_router

async def analyze_pid(pid_source_id, equipment_id):
    raw = object_store.get_raw_file(pid_source_id)
    if not raw: return VisionAnalysisResult(found=False)
    data, filename = raw
    pages = range(1, (object_store.get_page_count(pid_source_id) or 1)+1) if filename.lower().endswith('.pdf') else [1]
    for page in pages:
        image = object_store.get_file_page(pid_source_id, page) if filename.lower().endswith('.pdf') else data
        if not image: raise ValueError(f"Cannot render page {page}")
        response = await model_router.generate_vision(
            prompt=f"Locate equipment {equipment_id} on this image. Return JSON: found (boolean), connections (directly connected equipment tags), confidence (0 to 1), bounding_box (ymin,xmin,ymax,xmax in 0..1000 or null), visual_description. Report only visible facts. Do not infer hidden topology or recommend operational actions.",
            image_bytes=image, format='json')
        result = VisionAnalysisResult(**json.loads(response))
        if not 0 <= result.confidence <= 1: raise ValueError("Invalid visual confidence")
        if result.bounding_box and (len(result.bounding_box)!=4 or any(v<0 or v>1000 for v in result.bounding_box)):
            raise ValueError("Invalid bounding box")
        if result.found:
            result.visual_description = f"Page {page}: {result.visual_description or ''}"
            return result
    return VisionAnalysisResult(found=False, confidence=0)

async def get_connection_chain(equipment_id):
    return []  # No document-scoped topology was supplied.
>>>>>>> 3f2aad0720f98c9ec9e0ece4edaeae6fd36f9058
