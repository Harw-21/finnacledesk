"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool accepts no input."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. It returns the claims of the authenticated employee only.

    Returns: a JSON list of expense claim objects, newest first (sorted by expense_date descending).
    Each claim has these fields:
    - claim_id: string, the unique claim identifier (e.g. "EXP-0033")
    - employee_id: string, the employee who submitted the claim (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format, the date of the expense (e.g. "2026-12-07")
    - vendor: string, where the expense was made (e.g. "The Bay Leaf")
    - category: string, the expense category (e.g. "client_entertainment", "meal", "local_conveyance")
    - amount: number in rupees (e.g. 4200)
    - status: string, approval status (e.g. "pending", "approved")
    - decided_by: string, who approved it, or empty if pending (e.g. "AUTO-001" or "")
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted (e.g. "2026-12-08")

    If the employee has no claims, returns an empty list [].
    """
    # Read who is asking from the request metadata (set by the desk, never by the model)
    asker = getattr(ctx.request_context.meta, "asker_id", None)
    if asker is None:
        raise ValueError("asker_id is required in request metadata")

    logger.info("get_my_expense_claims called by %s", asker)

    # Read and filter the claims CSV
    claims_file = Path("data/expense_claims.csv")
    claims = []

    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker:
                # Convert amount from string to int
                claim = dict(row)
                claim["amount"] = int(claim["amount"])
                claims.append(claim)

    # Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)

    return json.dumps(claims, ensure_ascii=False)

