#!/usr/bin/env python3
"""Verify complete coverage and sample signal quality for re-recorded B replies."""
import aifc
import array
from pathlib import Path
import subprocess
import sys
import tempfile

from rebuild_card_answers import dialogue_replies, OUT


def main():
    replies = dialogue_replies()
    assert len(replies) >= 1200, f"Unexpectedly few B reply clips: {len(replies)}"
    missing = [aid for aid in replies if not (OUT / (aid + ".m4a")).is_file()]
    too_small = [aid for aid in replies if (OUT / (aid + ".m4a")).is_file()
                 and (OUT / (aid + ".m4a")).stat().st_size < 1024]
    assert not missing and not too_small, f"missing={missing[:8]} small={too_small[:8]}"
    sample_ids = sorted(replies)[::max(1, len(replies) // 16)][:16]
    # Always sample the actual card visible in the user's screenshot.
    assert "cwd_here_2" in replies
    sample_ids.append("cwd_here_2")
    with tempfile.TemporaryDirectory(prefix="answer_audit_") as directory:
        for aid in set(sample_ids):
            decoded = Path(directory) / (aid + ".aiff")
            subprocess.run(["afconvert", "-f", "AIFF", "-d", "BEI16",
                            str(OUT / (aid + ".m4a")), str(decoded)],
                           check=True, stderr=subprocess.PIPE)
            with aifc.open(str(decoded)) as audio:
                sample_rate = audio.getframerate()
                samples = array.array("h", audio.readframes(audio.getnframes()))
            if sys.byteorder == "little":
                samples.byteswap()
            assert sample_rate == 22050 and len(samples) > sample_rate * 0.4, aid
            peak = max(abs(v) for v in samples) / 32768
            assert peak < 0.78, f"{aid}: excessive peak {peak:.3f}"
            assert abs(samples[0]) < 1000 and abs(samples[-1]) < 1000, aid
    print(f"PASS: {len(replies)} complete B replies, {len(set(sample_ids))} decoded signal samples "
          "with peak headroom and faded boundaries")


if __name__ == "__main__":
    main()
