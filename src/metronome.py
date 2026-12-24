import time
import numpy as np
import sounddevice as sd


def generate_click(freq: float, duration: float = 0.04, sample_rate: int = 44100) -> np.ndarray:
    """Synthesizes a short click sound using a decaying sine wave."""
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    envelope = np.exp(-t * 60)
    wave = 0.5 * np.sin(2 * np.pi * freq * t) * envelope
    return wave.astype(np.float32)


class Metronome:
    def __init__(self, bpm: float = 100.0, beats_per_measure: int = 4, sample_rate: int = 44100):
        self.bpm = max(20.0, min(400.0, float(bpm)))
        self.beats_per_measure = beats_per_measure
        self.sample_rate = sample_rate
        self.beat_interval = 60.0 / self.bpm

        self.accent_click = generate_click(1200.0, sample_rate=sample_rate)
        self.normal_click = generate_click(800.0, sample_rate=sample_rate)

    def run_count_in_and_measures(self, total_measures: int = 2) -> float:
        """Plays 1 count-in measure followed by total_measures using a continuous audio stream. Returns the perf_counter() timestamp of beat 0."""
        total_beats = self.beats_per_measure * (1 + total_measures)
        active_click = None
        click_pos = 0

        def audio_callback(outdata, frames, time_info, status):
            nonlocal active_click, click_pos
            outdata.fill(0)
            if active_click is not None:
                remaining = len(active_click) - click_pos
                chunk = min(frames, remaining)
                outdata[:chunk, 0] = active_click[click_pos : click_pos + chunk]
                click_pos += chunk
                if click_pos >= len(active_click):
                    active_click = None
                    click_pos = 0

        with sd.OutputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            latency="low",
            callback=audio_callback,
        ):
            time.sleep(0.05)  # Let the audio stream stabilize
            start_time = time.perf_counter()
            measure_one_timestamp = start_time + (self.beats_per_measure * self.beat_interval)

            for beat_idx in range(total_beats):
                target_time = start_time + (beat_idx * self.beat_interval)
                while time.perf_counter() < target_time:
                    time.sleep(0.001)

                beat_in_measure = (beat_idx % self.beats_per_measure) + 1
                is_count_in = beat_idx < self.beats_per_measure

                # Trigger click inside the already-open stream
                active_click = None
                click_pos = 0
                active_click = self.accent_click if beat_in_measure == 1 else self.normal_click

                if is_count_in:
                    print(f"Count-in: {beat_in_measure}", flush=True)
                else:
                    measure_num = beat_idx // self.beats_per_measure
                    print(f"Measure {measure_num} | Beat {beat_in_measure}", flush=True)

            time.sleep(0.1)  # Let the final click finish cleanly

        return measure_one_timestamp


if __name__ == "__main__":
    metro = Metronome(bpm=100, beats_per_measure=4)
    print("Starting metronome test (100 BPM, 4/4)...")
    metro.run_count_in_and_measures(total_measures=2)
    print("Done.")
