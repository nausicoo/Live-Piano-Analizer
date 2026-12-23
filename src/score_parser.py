import music21 as m21


def parse_musicxml(filepath: str) -> dict:
    """Extracts the time signature and a chronologically sorted list of expected notes with beat positions and durations from a musicXML file."""
    # Load the musicXML file into a music21 score object
    score = m21.converter.parse(filepath)

    # search recursively for the first time signature in the score, default to 4/4 if not specified
    ts = score.recurse().getElementsByClass(m21.meter.TimeSignature).first()
    beats_per_measure = ts.numerator if ts else 4
    beat_unit = ts.denominator if ts else 4

    expected_notes = []

    # flatten measures and staves into a single timeline while keeping global beat offsets
    for element in score.flatten().notes:
        offset_beats = float(element.offset)
        duration_beats = float(element.quarterLength)

        if isinstance(element, m21.note.Note):
            expected_notes.append({
                "pitch": element.pitch.midi,
                "name": element.nameWithOctave,
                "beat": offset_beats,
                "duration": duration_beats,
            })
        elif isinstance(element, m21.chord.Chord):
            # Split chords into individual notes sharing the exact same beat offset (polyphony support)
            for p in element.pitches:
                expected_notes.append({
                    "pitch": p.midi,
                    "name": p.nameWithOctave,
                    "beat": offset_beats,
                    "duration": duration_beats,
                })

    # sort events chronologically by beat, then from lowest to highest pitch
    expected_notes.sort(key=lambda x: (x["beat"], x["pitch"]))

    return {
        "time_signature": f"{beats_per_measure}/{beat_unit}",
        "beats_per_measure": beats_per_measure,
        "notes": expected_notes,
    }


if __name__ == "__main__":
    from pathlib import Path

    # Resolve path relative to the project root, works from any working directory
    project_root = Path(__file__).resolve().parent.parent
    sample_file = project_root / "assets" / "ejercicio_prueba.musicxml"

    data = parse_musicxml(str(sample_file))
    print(f"Detected time signature: {data['time_signature']}")
    print(f"Total notes detected: {len(data['notes'])}")
    for n in data["notes"]:
        print(f"Beat {n['beat']:>4.1f} | {n['name']:<4} (MIDI {n['pitch']}) | dur: {n['duration']}")

