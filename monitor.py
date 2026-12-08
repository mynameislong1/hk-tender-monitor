import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List

import requests
from bs4 import BeautifulSoup


DEFAULT_URLS = [
    "https://example.com/tenders",
]


def fetch_html(url: str, timeout: int = 15) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; TenderMonitorBot/1.0)"
    }
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    return response.text


def parse_links(html: str, source_url: str) -> List[Dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    results: List[Dict[str, str]] = []
    for item in soup.select("a[href]"):
        title = " ".join(item.get_text().split())
        href = item.get("href", "").strip()
        if title and href:
            results.append(
                {
                    "title": title,
                    "url": href,
                    "source": source_url,
                }
            )
    return results


def summarize_with_grok(items: List[Dict[str, str]]) -> Dict[str, Any]:
    api_key = os.getenv("XAI_API_KEY", "").strip()
    if not api_key or not items:
        return {"enabled": False, "count": len(items), "highlights": items[:5]}

    payload = {
        "model": "grok-3-mini",
        "messages": [
            {
                "role": "system",
                "content": "Extract concise tender titles and deadlines as JSON.",
            },
            {
                "role": "user",
                "content": json.dumps(items[:10], ensure_ascii=False),
            },
        ],
        "temperature": 0.2,
    }
    resp = requests.post(
        "https://api.x.ai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=20,
    )
    resp.raise_for_status()
    return {"enabled": True, "raw": resp.json()}


def run_monitor(urls: List[str] | None = None) -> Dict[str, Any]:
    target_urls = urls or DEFAULT_URLS
    collected: List[Dict[str, str]] = []
    for url in target_urls:
        try:
            html = fetch_html(url)
            collected.extend(parse_links(html, url))
        except requests.RequestException as exc:
            collected.append({"source": url, "error": str(exc)})

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_entries": len(collected),
        "entries": collected[:20],
        "ai_summary": summarize_with_grok(
            [x for x in collected if "title" in x]
        ),
    }
    return report


if __name__ == "__main__":
    output = run_monitor()
    print(json.dumps(output, indent=2, ensure_ascii=False))
