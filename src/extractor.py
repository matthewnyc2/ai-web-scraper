"""S21: LLM extracts TabularRecords from PageContent."""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field

from src.config import LLMConfig
from src.llm import call_llm
from src.scraper import PageContent


@dataclass
class TabularRecord:
    record_id: str
    source_url: str
    fields: dict[str, str]
    is_duplicate: bool = False


async def extract_records(
    config: LLMConfig,
    page_content: PageContent,
    raw_text: str,
) -> list[TabularRecord]:
    """S21: Send page text to LLM to extract structured tabular records."""
    # Truncate text to avoid token limits
    page_text = page_content.text[:8000]

    prompt = (
        f"The user wants to collect this data: \"{raw_text}\"\n\n"
        f"Here is the text content from {page_content.source_url}:\n"
        f"---\n{page_text}\n---\n\n"
        "Extract all relevant data records as a JSON array of objects. "
        "Each object should have consistent keys representing column names. "
        "Return ONLY the JSON array, nothing else. "
        "If no relevant data is found, return an empty array: []"
    )

    response = await call_llm(config, prompt)
    records: list[TabularRecord] = []

    try:
        # Find JSON array in response
        match = re.search(r'\[.*\]', response, re.DOTALL)
        if match:
            data = json.loads(match.group())
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and item:
                        # Convert all values to strings
                        fields = {str(k): str(v) for k, v in item.items()}
                        records.append(
                            TabularRecord(
                                record_id=str(uuid.uuid4()),
                                source_url=page_content.source_url,
                                fields=fields,
                            )
                        )
    except (json.JSONDecodeError, TypeError):
        pass

    return records
