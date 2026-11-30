"""Narration: one Voicebox (Kokoro "Michael") clip per beat, assembled into one WAV per scene.

Writes assets/voice/<scene>.wav and tools/voice-timing.json (beat start/end in scene seconds).
Clips are cached in tools/.voice-cache by text hash, so editing one line re-records only that line.
Run: python3 tools/voice.py
"""
import hashlib, json, os, time, urllib.request, wave

API = "http://127.0.0.1:17493"
PROFILE = "98cc0d56-2f3d-4d0c-bbb4-5b091cab8991"   # Voicebox profile "Michael" (kokoro am_michael)
LEAD, GAP, TAIL = 0.5, 0.45, 0.9                      # seconds of silence: before first beat, between beats, after last

SCRIPT = {
    "plot": [
        "You study for one hour, and score sixty-three. Two hours, sixty-four. Three hours, eighty-three.",
        "Is there one straight line that passes through all three points?",
        "A line has two dials: where it starts, C, and how steep it is, D. Turn them however you like. "
        "You can hit any two points, but never all three.",
        "As equations, each point demands that C, plus D times the hours, equals the score. "
        "That's three equations, but only two unknowns, and they disagree. There is no solution.",
        "So we ask a better question. Not, what is the solution? But, what is the best we can do?",
    ],
    "squares": [
        "Any line misses each point by some amount. Call those misses the errors.",
        "Least squares says: square each error, and add them up. The best line makes that total as small as possible.",
        "Here the squares are literal. Wiggle the line, and the total area changes. "
        "There is exactly one line where it's smallest.",
    ],
    "space": [
        "To find it, here's the trick. Stack the three scores into a single arrow, b, in three dimensional space.",
        "Every possible line makes three predictions, which is another arrow. "
        "And all those prediction arrows lie on one flat plane.",
        "The scores arrow sticks out of that plane. That's exactly why no line is perfect.",
        "The error is the gap between b and a prediction. To make it shortest, drop straight down from b onto "
        "the plane, like a shadow at noon. The error meets the plane at a right angle.",
    ],
    "normal": [
        "Right angles have a simple test. Multiply matching entries, and add. If you get zero, they're perpendicular.",
        "The error must pass that test against both directions of the plane: the column of ones, "
        "and the column of hours.",
        "Written with matrices, that's A transpose, times e, equals zero. Rearranged, it's the normal equation: "
        "A transpose A, x hat, equals A transpose b. Two equations, two unknowns, one answer.",
    ],
    "solve": [
        "For our scores, it gives C equals fifty, and D equals ten. Fifty points to start, "
        "plus about ten points for every hour of study.",
        "The errors are three, minus six, and three. Three, minus six, plus three, is zero. "
        "Three, minus twelve, plus nine, is zero. Perpendicular, as promised.",
    ],
    "outro": [
        "With a thousand data points, the arrow lives in a thousand dimensions, and we can't draw it. "
        "But the idea is the same: drop the data straight down onto everything your model can make.",
        "That's least squares, the engine inside every trend line. "
        "When there's no perfect answer, the best one is the shadow.",
    ],
}

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".voice-cache")
OUT = os.path.join(HERE, "..", "assets", "voice")


def call(path, body=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def clip(text):
    path = os.path.join(CACHE, hashlib.md5((PROFILE + text).encode()).hexdigest() + ".wav")
    if not os.path.exists(path):
        gid = json.loads(call("/generate", {"profile_id": PROFILE, "text": text, "engine": "kokoro"}))["id"]
        for _ in range(300):
            st = json.loads(call(f"/history/{gid}"))
            if st["status"] == "completed":
                break
            if st["status"] in ("failed", "error", "cancelled"):
                raise RuntimeError(f"Voicebox failed on: {text[:40]}… {st.get('error')}")
            time.sleep(1)
        else:
            raise RuntimeError("Voicebox timed out")
        with open(path, "wb") as f:
            f.write(call(f"/audio/{gid}"))
    return path


def main():
    os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    timing = {}
    for scene, beats in SCRIPT.items():
        frames, params, t, marks = b"", None, LEAD, []
        for text in beats:
            with wave.open(clip(text)) as w:
                params = params or w.getparams()
                assert w.getframerate() == params.framerate and w.getnchannels() == params.nchannels
                data = w.readframes(w.getnframes())
                d = w.getnframes() / w.getframerate()
            frames += b"\0" * (int(round(t * params.framerate)) * params.sampwidth * params.nchannels - len(frames))
            frames += data
            marks.append({"start": round(t, 2), "end": round(t + d, 2), "text": text})
            t += d + GAP
        total = round(t - GAP + TAIL, 2)
        with wave.open(os.path.join(OUT, f"{scene}.wav"), "wb") as w:
            w.setparams(params)
            w.writeframes(frames)
        timing[scene] = {"duration": total, "beats": marks}
        print(f"{scene:8s} {total:6.2f}s  " + "  ".join(f"{m['start']}-{m['end']}" for m in marks))
    with open(os.path.join(HERE, "voice-timing.json"), "w") as f:
        json.dump(timing, f, indent=1)
    print("total", round(sum(s["duration"] for s in timing.values()), 2))


if __name__ == "__main__":
    main()
