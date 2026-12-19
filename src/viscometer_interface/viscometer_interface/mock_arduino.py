import os
import pty
import tty
import time
import select
import math


def main():
    # Create a virtual serial port
    master_fd, slave_fd = pty.openpty()

    tty.setraw(slave_fd)

    serial_port = os.ttyname(slave_fd)

    print("\nVirtual Arduino is running.")
    print(f"Serial port: {serial_port}")
    print("Use this port in serial_bridge.py")
    print("Press Ctrl+C to stop.\n", flush=True)

    target_rpm = 0.0
    current_rpm = 0.0
    temperature = 25.0

    last_update = time.time()
    last_send = time.time()

    received_data = ""

    try:
        while True:
            now = time.time()

            # Receive commands from ROS 2 bridge
            ready, _, _ = select.select([master_fd], [], [], 0.01)

            if ready:
                try:
                    data = os.read(master_fd, 1024).decode(
                        "utf-8", errors="ignore"
                    )

                    received_data += data

                except OSError:
                    time.sleep(0.1)
                    continue

                received_data += data

                while "\n" in received_data:
                    line, received_data = received_data.split("\n", 1)
                    line = line.strip()

                    if line.startswith("SPEED:"):
                        try:
                            target_rpm = float(line.split(":")[1])
                            target_rpm = max(0.0, min(target_rpm, 130.0))

                            print(
                                f"Received target speed: {target_rpm} RPM",
                                flush=True
                            )

                        except ValueError:
                            print("Invalid speed command", flush=True)

            # Simulate motor response
            dt = now - last_update

            if dt > 0:
                difference = target_rpm - current_rpm

                current_rpm += difference * min(dt * 2.0, 1.0)

                last_update = now

            # Simulate temperature variation
            temperature = 25.0 + 0.5 * math.sin(now / 10.0)

            # Send sensor readings every 0.2 seconds
            if now - last_send >= 0.2:

                message = (
                    f"TEMP:{temperature:.2f},"
                    f"RPM:{current_rpm:.2f}\n"
                )

                os.write(master_fd, message.encode("utf-8"))

                print(
                    f"Sent: TEMP={temperature:.2f} C, "
                    f"RPM={current_rpm:.2f}",
                    flush=True
                )

                last_send = now

    except KeyboardInterrupt:
        print("\nVirtual Arduino stopped.")

    finally:
        os.close(master_fd)


if __name__ == "__main__":
    main()