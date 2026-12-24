from dataclasses import dataclass
import time
import mido

from src.metronome import Metronome


@dataclass
class RecordedNote:
    midi_note: int
    velocity: int
    time_sec: float   # seconds relative to beat 0 (start of measure 1)
    beat: float       # position in beats relative to beat 0


def record_performance(
    bpm: float = 100.0,
    beats_per_measure: int = 4,
    total_measures: int = 2,
    port_index: int = 0,
    latency_offset_sec: float = 0.08
) -> list[RecordedNote]:
    """Runs the metronome (1 count-in measure + total_measures) while recording live MIDI note_on events from the selected port."""
    ports = mido.get_input_names()
    if not ports:
        raise RuntimeError("No MIDI input devices detected.")

    port_name = ports[port_index]
    raw_events: list[tuple[float, int, int]] = []

    def midi_callback(msg: mido.Message) -> None:
        # Ignore note_off and note_on with velocity 0
        if msg.type == "note_on" and msg.velocity > 0:
            raw_events.append((time.perf_counter(), msg.note, msg.velocity))

    metro = Metronome(bpm=bpm, beats_per_measure=beats_per_measure)
    print(f"Using MIDI port: '{port_name}'")
    print(f"Be ready. {bpm} BPM | {beats_per_measure}/4 | {total_measures} measures\n")

    with mido.open_input(port_name, callback=midi_callback):
        measure_one_time = metro.run_count_in_and_measures(total_measures=total_measures)
        # Small tail buffer so the very last note is not cut off
        time.sleep(metro.beat_interval * 0.5)

    recorded_notes: list[RecordedNote] = []
    for timestamp, note, velocity in raw_events:
        rel_sec = (timestamp - measure_one_time) - latency_offset_sec
        rel_beat = rel_sec / metro.beat_interval

        # Keep notes from slightly before beat 0 (-0.5 beats) onward
        if rel_beat >= -0.5:
            recorded_notes.append(
                RecordedNote(
                    midi_note=note,
                    velocity=velocity,
                    time_sec=round(rel_sec, 4),
                    beat=round(rel_beat, 3),
                )
            )

    return recorded_notes


if __name__ == "__main__":
    # quick test: 1 count-in measure plus 2 measures at 90 BPM in 4/4
    notes = record_performance(bpm=90, beats_per_measure=4, total_measures=2, port_index=0)

    print(f"\n--- Recorded {len(notes)} notes ---")
    for n in notes:
        print(f"MIDI {n.midi_note:3d} | Vel {n.velocity:3d} | Beat {n.beat:6.3f} ({n.time_sec:+.3f}s)")
