#!/usr/bin/env python3
"""Regenerate the film's Thai voice clips with Edge-TTS Premwadee Neural."""
import asyncio
import json
from pathlib import Path

import edge_tts

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets" / "voice" / "premwadee"
VOICE = "th-TH-PremwadeeNeural"


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    timeline = json.loads((HERE / "timeline.json").read_text(encoding="utf-8"))
    for item in timeline["voice"]:
        name = Path(item["file"]).name
        target = OUT / name
        for attempt in range(1, 6):
            try:
                # Leave neutral prosody out of the request; Microsoft's endpoint can
                # reject an explicit +0% / +0Hz prosody element with an empty response.
                communicate = edge_tts.Communicate(text=item["text"], voice=VOICE)
                await communicate.save(str(target))
                break
            except Exception as exc:
                if attempt == 5:
                    raise
                wait = min(15, 2 * attempt)
                print(f"retry {name} after {type(exc).__name__}; waiting {wait}s", flush=True)
                await asyncio.sleep(wait)
        print(target)
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
