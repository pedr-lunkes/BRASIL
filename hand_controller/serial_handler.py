import serial
import threading
import time


class SerialHandler(threading.Thread):
    """
    Handles serial communication in its own thread. 
    """
    def __init__(self, mediator, port="ttyUSB0", baudrate=115200):
        # Initialize the thread
        super().__init__(daemon=True)
        self.mediator = mediator
        self.port = port
        self.baudrate = baudrate
        self.serial_conn = None
        self.running = threading.Event()
        self.running.set() # Set the running flag to true
        
        # Subscribe this handler's callback method to the slider topic
        self.mediator.subscribe("serial", self.send_servo_angle)
        
        print("SerialHandler: Initialized and subscribed to 'slider'.")

    def run(self):
        """
        The main thread execution method. Initializes the serial connection.
        """
        try:
            # Initialize the serial connection
            self.serial_conn = serial.Serial(self.port, self.baudrate, timeout=1)
            
            # Keep the thread alive while the main application runs
            while self.running.is_set():
                time.sleep(0.1) # Prevents the thread from consuming excessive CPU
                
        except serial.SerialException as e:
            print(f"SerialHandler ERROR: Could not open port {self.port}. Is the device connected? Error: {e}")
        except Exception as e:
            print(f"SerialHandler UNEXPECTED ERROR: {e}")
        finally:
            if self.serial_conn and self.serial_conn.is_open:
                self.serial_conn.close()
            print("SerialHandler: Thread terminated.")

    def stop(self):
        """Signals the thread to stop execution."""
        self.running.clear()

    def send_servo_angle(self, data: str):
        """
        Callback method that receives data from the Mediator and sends it 
        over the serial port.
        """
        if self.serial_conn and self.serial_conn.is_open:
            data_to_send = data.encode('utf-8')
            self.serial_conn.write(data_to_send)
        else:
            print(f"SerialHandler WARNING: Cannot send {data}. Serial port not open.")
