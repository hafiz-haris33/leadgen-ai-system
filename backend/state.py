"""
The single shared state object passed between all 8 LangGraph nodes.
Kept as a TypedDict (LangGraph's preferred state format) rather than Pydantic
so it can be freely mutated/merged between node calls.
"""
from typing import TypedDict, List, Optional, Dict, Any


class PipelineState(TypedDict, total=False):
    # ---- Pipeline inputs ----
    niche: str                          # e.g. "Dentist"
    location: str                       # e.g. "New York, NY"

    # ---- Agent 1 (Scraper) ----
    csv_path: str
    scraped_count: int

    # ---- Agent 2 (Email Finder) ----
    enriched_count: int
    dropped_no_email_count: int

    # ---- Agent 3 (DB Ingestion) ----
    batch_business_ids: List[int]       # the 20 business.id rows selected this run

    # ---- Agent 4 (Website Analyzer) ----
    audits: Dict[int, Dict[str, Any]]   # business_id -> audit dict

    # ---- Agent 5/6 (Copywriter <-> QA loop) ----
    current_business_id: Optional[int]
    current_business: Optional[Dict[str, Any]]
    draft_subject: Optional[str]
    draft_body: Optional[str]
    qa_score: Optional[int]
    qa_feedback: Optional[str]
    rewrite_count: int
    approved: bool

    # index into batch_business_ids used to loop agent5<->6<->7 per-business
    batch_index: int

    # ---- Agent 7 (Sender) ----
    sent_count: int

    # ---- Agent 8 (Analyst) ----
    weekly_report: Optional[Dict[str, Any]]

    # ---- Misc / logging ----
    log: List[str]
