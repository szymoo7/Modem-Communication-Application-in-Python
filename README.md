# Modem Communication Application in Python

This project provides a Python application to communicate with modems over serial ports. It supports sending AT commands, dialing, answering calls, terminal mode communication, and file transfers using the XMODEM protocol.

---

## Features

- Connect to a modem via serial port  
- Send and receive AT commands  
- Dial or answer phone calls  
- Terminal-to-terminal mode for real-time communication  
- File transfer using XMODEM (send and receive)  
- Multithreaded data reception  

---

## How It Works

1. **Modem Connection**  
   The `ModemCommunicator` class handles opening a serial connection, sending commands, and reading responses.

2. **AT Commands**  
   Send standard Hayes AT commands to control the modem, such as `ATZ`, `ATE0`, `ATH`, etc.

3. **Data Communication**  
   - Switches between COMMAND and DATA modes using `ModemState`  
   - Real-time data reception in a separate thread  
   - Terminal mode allows sending messages interactively  

4. **File Transfer**  
   Uses the `xmodem` library for reliable file transfer over serial connection.

---

## Installation

1. Create a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
```

2. Install required packages:
```
pip install -r requirements.txt
```

---

## Usage

Run the main script:

```powershell
python main.py
```

Follow the menu prompts to:

* Initialize the modem
* Test AT commands
* Dial a number
* Answer a call
* Enter terminal mode
* Send AT commands manually
* Hang up
* Send or receive a file via XMODEM
* Exit the program

---

## Project Structure

```
├── main.py        # Main script for modem communication
├── requirements.txt
└── README.md      # Project documentation
```

---

## Purpose

This project was completed as part of the course **Peripheral Devices**.  
It demonstrates serial communication with modems, handling AT commands, real-time data exchange, and file transfer over serial links.

