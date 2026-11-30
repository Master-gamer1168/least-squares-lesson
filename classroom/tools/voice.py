"""Narration (classroom film): one Voicebox (Kokoro "Michael") clip per beat, assembled into one WAV per scene.

Writes assets/voice/<scene>.wav and tools/voice-timing.json (beat start/end in scene seconds).
Clips are cached in tools/.voice-cache by text hash, so editing one line re-records only that line.
Run: python3 tools/voice.py
"""
import hashlib, json, os, time, urllib.request, wave

API = "http://127.0.0.1:17493"
PROFILE = "98cc0d56-2f3d-4d0c-bbb4-5b091cab8991"   # Voicebox profile "Michael" (kokoro am_michael)
LEAD, GAP, TAIL = 0.5, 0.45, 0.9                      # seconds of silence: before first beat, between beats, after last

SCRIPT = {
    "intro": [
        "Last time, we fit a line to three points. Today, the points are you.",
        "Here's an in-class experiment. What's the best way to study linear algebra? Least squares can help us find out.",
    ],
    "survey": [
        "At the start of class, everyone takes a short, ungraded quiz, and answers four questions about how they studied.",
        "Hours studied. Practice problems worked. How many separate days they studied. And hours of sleep the night before.",
        "Stack the answers, and each student becomes one row. The quiz scores become the vector b. "
        "Each habit becomes a column of A.",
    ],
    "single": [
        "Start with one habit at a time. Plot hours against score, and fit the least squares line.",
        "Now try practice problems. Same students, same scores, a different column.",
        "Which habit explains the scores better? Compare what's left over. "
        "The smaller the total of squared errors, the better the fit.",
    ],
    "curve": [
        "But a straight line can never find an optimum. It just keeps going up, as if more is always better.",
        "To find a sweet spot, add one more column: the habit, squared. Now least squares fits a parabola.",
        "Its peak is where extra effort stops paying off. In this example class, sleep peaks just past seven hours.",
    ],
    "multi": [
        "Habits also work together. So put two in the model at once: practice problems, and days spread out.",
        "Now the model is a plane over a floor of habits, and each student sits a little above or below it.",
        "A just gains a column. The normal equation, A transpose A, x hat, equals A transpose b, "
        "solves it exactly the same way.",
    ],
    "caution": [
        "Two warnings for the discussion. First, squares let outliers shout. "
        "Add one extreme point, and the whole line swings toward it.",
        "A miss of ten counts a hundred times more than a miss of one.",
        "Second, a pattern is not a cause. Strong students may simply do more problems. "
        "The line describes our class. It doesn't prescribe a habit.",
    ],
    "outro": [
        "So the lesson runs in four steps: survey, stack, solve, and question.",
        "The class becomes the data, and the best fit becomes the discussion.",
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
