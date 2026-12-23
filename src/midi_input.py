import time
import mido


def list_midi_inputs() -> list[str]:
    """Returns a list of all available midi input port names."""
    return mido.get_input_names()


def test_all_midi_ports() -> None:
    """Opens all available midi input ports simultaneously to see which one receives data."""
    ports = list_midi_inputs()

    if not ports:
        print("No MIDI devices detected. Check your USB connection and power.")
        return

    open_ports = []
    print("Opening all detected MIDI ports:")

    for idx, name in enumerate(ports):
        try:
            # Use a callback so we can listen to every port at the same time
            port = mido.open_input(
                name,
                callback=lambda msg, p=name: print(f"[{p}] -> {msg}", flush=True),
            )
            open_ports.append(port)
            print(f"  Listening on [{idx}] {name}")
        except Exception as e:
            print(f"  Error: Could not open [{idx}] {name}: {e}")

    if not open_ports:
        print("\nCould not open any MIDI port. Make sure no DAW is running.")
        return

    print("\nPlay some keys on your MIDI device (Press stop to exit)...", flush=True)

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nMIDI test stopped.")
    finally:
        for port in open_ports:
            port.close()


if __name__ == "__main__":
    test_all_midi_ports()
