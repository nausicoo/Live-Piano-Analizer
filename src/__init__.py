import mido


def list_midi_inputs() -> list[str]:
    """returns a list of all available MIDI input port names."""
    return mido.get_input_names()


def test_live_midi() -> None:
    """Listens to the first available midi keyboard and prints incoming notes."""
    ports = list_midi_inputs()

    if not ports:
        print("No MIDI devices detected. Check your USB connection and power.")
        return

    print("Detected MIDI input ports:")
    for idx, name in enumerate(ports):
        print(f"  [{idx}] {name}")

    # Open the first detected port
    port_name = ports[0]
    print(f"\nListening on: '{port_name}' (Press stop or Ctrl+C to exit)...")

    with mido.open_input(port_name) as inport:
        try:
            for msg in inport:
                # Some keyboards send note_on with velocity 0 instead of note_off
                if msg.type == "note_on" and msg.velocity > 0:
                    print(f"Note: {msg.note:<3} | Velocity: {msg.velocity:<3}")
        except KeyboardInterrupt:
            print("\nMIDI test stopped.")


if __name__ == "__main__":
    test_live_midi()
