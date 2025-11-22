import serial
import time
import threading
from enum import Enum
from xmodem import XMODEM


class ModemState(Enum):
    COMMAND = 1
    DATA = 2


class ModemCommunicator:
    def __init__(self, port='COM1', baudrate=56000, timeout=1):

        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.serial_conn = None
        self.state = ModemState.COMMAND
        self.receiving = False
        self.escape_sequence = "+++"

    def connect(self):
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout
            )
            print(f"Połączono z modemem na porcie {self.port}")
            return True
        except serial.SerialException as e:
            print(f"Błąd połączenia: {e}")
            return False

    def disconnect(self):
        if self.serial_conn and self.serial_conn.is_open:
            self.serial_conn.close()
            print("Rozłączono z modemem")

    def send_at_command(self, command, wait_response=True):
        if not self.serial_conn or not self.serial_conn.is_open:
            print("Brak połączenia z modemem")
            return None

        if not command.upper().startswith('AT'):
            command = 'AT' + command

        cmd = (command + '\r\n').encode()
        self.serial_conn.write(cmd)
        print(f"Wysłano: {command}")

        if wait_response:
            time.sleep(0.5)
            response = self.read_response()
            return response
        return None

    def read_response(self, timeout=2):
        response = ""
        start_time = time.time()

        while time.time() - start_time < timeout:
            if self.serial_conn.in_waiting > 0:
                data = self.serial_conn.read(self.serial_conn.in_waiting)
                response += data.decode('utf-8', errors='ignore')
                time.sleep(0.1)
            else:
                if response:
                    break
                time.sleep(0.1)

        if response:
            print(f"Odpowiedź: {response.strip()}")
        return response

    def initialize_modem(self):
        print("\n=== Inicjalizacja modemu ===")
        self.send_at_command('ATZ')
        time.sleep(1)
        self.send_at_command('AT')
        self.send_at_command('ATE0')
        self.send_at_command('ATQ0')
        self.send_at_command('ATV1')
        print("Inicjalizacja zakończona\n")

    def dial(self, number):
        print(f"\nWybieranie numeru: {number}")
        self.send_at_command(f'ATDT{number}')
        self.state = ModemState.DATA

    def answer_call(self):
        print("\nOdbieranie połączenia...")
        self.send_at_command('ATA')
        self.state = ModemState.DATA

    def hangup(self):
        print("\nRozłączanie...")

        if self.state == ModemState.DATA:
            time.sleep(1)
            self.serial_conn.write(self.escape_sequence.encode())
            time.sleep(1)
            self.state = ModemState.COMMAND

        self.send_at_command('ATH')

    def send_data(self, data):
        if self.state != ModemState.DATA:
            print("Modem nie jest w trybie DATA")
            return

        if isinstance(data, str):
            data = data.encode()

        self.serial_conn.write(data)

    def receive_data(self, callback=None):
        self.receiving = True

        def receive_loop():
            while self.receiving:
                if self.serial_conn.in_waiting > 0:
                    data = self.serial_conn.read(self.serial_conn.in_waiting)

                    if callback:
                        callback(data)
                    else:
                        print(data.decode('utf-8', errors='ignore'), end='')

                time.sleep(0.1)

        thread = threading.Thread(target=receive_loop, daemon=True)
        thread.start()

    def stop_receiving(self):
        self.receiving = False

    def test_at_commands(self):
        print("\n=== Test komend Hayes'a ===\n")

        commands = [
            ('AT', 'Sprawdzenie komunikacji'),
            ('ATI', 'Informacje o modemie'),
            ('ATE0', 'Wyłączenie echa'),
            ('ATE1', 'Włączenie echa'),
            ('ATQ0', 'Włączenie kodów wynikowych'),
            ('ATV1', 'Odpowiedzi tekstowe'),
            ('ATH', 'Rozłączenie'),
        ]

        for cmd, description in commands:
            print(f"\n{description}:")
            self.send_at_command(cmd)
            time.sleep(0.5)

    def file_send(self):
        def getc(size, timeout=1):
            return self.serial_conn.read(size) or None

        def putc(data, timeout=1):
            return self.serial_conn.write(data)

        modem = XMODEM(getc, putc)
        stream = open('C:\\Users\\lab\\Desktop\\zad11_modem\\test.txt', 'rb')
        print(f"\n[WYSŁANO PLIK]: {stream.read()}")
        modem.send(stream)

    def file_recv(self):
        def getc(size, timeout=1):
            return self.serial_conn.read(size) or None

        def putc(data, timeout=1):
            return self.serial_conn.write(data)

        modem = XMODEM(getc, putc)
        stream = open('output.txt', 'wb')

        modem.recv(stream)


def terminal_mode(modem):
    print("\n=== Tryb Terminal-Terminal ===")
    print("Wpisz wiadomość i naciśnij ENTER aby wysłać")
    print("Wpisz 'quit' aby wyjść\n")

    def print_received(data):
        print(f"\n[ODEBRANO]: {data.decode('utf-8', errors='ignore')}")
        print("[TY]: ", end='', flush=True)

    modem.receive_data(callback=print_received)

    try:
        while True:
            message = input("[TY]: ")

            if message.lower() == 'quit':
                break

            modem.send_data(message + '\n')

    except KeyboardInterrupt:
        print("\nPrzerwano przez użytkownika")
    finally:
        modem.stop_receiving()


def main():
    print("=" * 50)
    print("APLIKACJA DO KOMUNIKACJI Z MODEMEM")
    print("=" * 50)

    port = input("Podaj port COM (np. COM1, /dev/ttyUSB0) [COM1]: ").strip() or 'COM1'
    baudrate = input("Podaj prędkość (baudrate) [56000]: ").strip() or '56000'

    modem = ModemCommunicator(port=port, baudrate=int(baudrate))

    if not modem.connect():
        return

    try:
        while True:
            print("\n" + "=" * 50)
            print("MENU GŁÓWNE")
            print("=" * 50)
            print("1. Inicjalizacja modemu")
            print("2. Test komend AT")
            print("3. Wybierz numer (dial)")
            print("4. Odbierz połączenie (answer)")
            print("5. Tryb terminal-terminal")
            print("6. Wyślij własną komendę AT")
            print("7. Rozłącz (hangup)")
            print("8. Wyślij plik testowy (xmodem)")
            print("9. Odbierz plik i wypisz na ekran")
            print("10. Wyjście")
            print("=" * 50)

            choice = input("\nWybierz opcję: ").strip()

            if choice == '1':
                modem.initialize_modem()

            elif choice == '2':
                modem.test_at_commands()

            elif choice == '3':
                number = input("Podaj numer telefonu: ").strip()
                modem.dial(number)

            elif choice == '4':
                modem.answer_call()

            elif choice == '5':
                if modem.state != ModemState.DATA:
                    print("Najpierw nawiąż połączenie (opcja 3 lub 4)")
                else:
                    terminal_mode(modem)

            elif choice == '6':
                command = input("Podaj komendę AT: ").strip()
                modem.send_at_command(command)

            elif choice == '7':
                modem.hangup()

            elif choice == '8':
                modem.file_send()

            elif choice == '9':
                modem.file_recv()

            elif choice == '10':
                break

            else:
                print("Nieprawidłowy wybór")

    except KeyboardInterrupt:
        print("\n\nPrzerwano przez użytkownika")

    finally:
        modem.disconnect()
        print("\nProgram zakończony")


if __name__ == "__main__":
    main()