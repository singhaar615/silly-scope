import argparse
from collections import deque
import math
import struct
import time

PACKET = struct.Struct("<6HI") 
HEADER = struct.pack("<HH", 1, PACKET.size)
WINDOW = 2048


def extract_samples(buffer):
    """Consume complete packets, retaining partial headers and packets."""
    offset = 0
    while True:
        start = buffer.find(HEADER, offset)
        if start < 0:
            # Keep up to three bytes that might begin the next header.
            del buffer[:max(offset, len(buffer) - len(HEADER) + 1)]
            return
        if len(buffer) - start < PACKET.size:
            del buffer[:start]
            return
        _, _, ch1, ch2, _, _, _ = PACKET.unpack_from(buffer, start)
        offset = start + PACKET.size
        yield ch1, ch2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("port", nargs="?", help="Windows serial port, e.g. COM5")
    group.add_argument("--demo", action="store_true", help="use simulated UART packets")
    args = parser.parse_args()

    import matplotlib.pyplot as plt
    import serial

    port = None
    if args.port:
        try:
            port = serial.Serial(args.port, 115200, timeout=0)
        except serial.SerialException as exc:
            parser.exit(1, f"Could not open {args.port}: {exc}\n")

    buffer = bytearray()
    channels = [deque(maxlen=WINDOW), deque(maxlen=WINDOW)]
    count = 0
    source = "Simulated data" if args.demo else args.port
    try:
        fig, axes = plt.subplots(2, 1, sharex=True, constrained_layout=True)
        title = fig.suptitle(f"{source} | waiting for packets")
        lines = []
        for axis, label, color in zip(axes, ("CH1", "CH2"), ("tab:blue", "tab:orange")):
            line, = axis.plot([], [], color=color)
            lines.append(line)
            axis.set_ylabel(f"{label} (counts)")
            axis.set_ylim(-64, 4159)  #12-bit right-aligned ADC
            axis.grid(alpha=0.25)
        axes[-1].set_xlim(0, WINDOW - 1)
        axes[-1].set_xlabel("Received sample index within window")
        last_packet = None
        timer = fig.canvas.new_timer(interval=40)

        def update():
            nonlocal count, last_packet
            if args.demo:
                for i in range(count, count + 16):
                    a = round(2048 + 1400 * math.sin(i / 40))
                    b = 3000 if i % 160 < 80 else 1000
                    buffer.extend(PACKET.pack(1, PACKET.size, a, b, 0, 0, 0))
            else:
                try:
                    buffer.extend(port.read(min(port.in_waiting, 65536)))
                except (serial.SerialException, OSError) as exc:
                    title.set_text(f"Serial disconnected: {exc}")
                    timer.stop()
                    fig.canvas.draw_idle()
                    return

            previous_count = count
            for a, b in extract_samples(buffer):
                channels[0].append(a)
                channels[1].append(b)
                count += 1
            if count != previous_count:
                last_packet = time.monotonic()
                for line, values in zip(lines, channels):
                    line.set_data(range(len(values)), list(values))
                title.set_text(f"{source} | {count} packets | CH1 {a} | CH2 {b}")
            elif last_packet is not None and time.monotonic() - last_packet > 1:
                title.set_text(f"{source} | stream paused | {count} packets")
                last_packet = None
            else:
                return
            fig.canvas.draw_idle()

        timer.add_callback(update)
        timer.start()
        plt.show()
    finally:
        if port is not None:
            port.close()


if __name__ == "__main__":
    main()
