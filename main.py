import tkinter as tk

from mediator import Mediator
from hand_controller.slider import SliderComponent
from hand_controller.serial_handler import SerialHandler


port = "/dev/ttyACM0"
baudrate = 115200

n_sliders = 2
servos = [0]*n_sliders

class Main():
    def __init__(self):
        self.mediator = Mediator()

        self.root = tk.Tk()
        self.root.title("Multi-Servo Control Panel")

        serial_handler = SerialHandler(self.mediator, port, baudrate)
        serial_handler.start()

        slider_container_frame = tk.ttk.Frame(self.root)
        slider_container_frame.pack(pady=10, padx=10)

        self.sliders = [0]*n_sliders
        for i in range(n_sliders):
            self.sliders[i] = SliderComponent(
                parent_frame=slider_container_frame, 
                mediator=self.mediator, 
                topic=f"slider{i}",
                min_val=0, 
                max_val=180, 
                label_text=f"Servo {i} Angle"
            )

            self.mediator.subscribe(f"slider{i}", lambda data, index=i: self.update_servo(data, index))

        def on_closing():
            serial_handler.stop()
            self.root.destroy()
            
        self.root.protocol("WM_DELETE_WINDOW", on_closing)

        # Start the Tkinter event loop
        self.root.mainloop()

    def update_servo(self, data, index: int):
        try:
            servos[index] = data
            self.publish_serial()
        
        except IndexError:
            print(f"Error: Servo index {index} is out of range.")
        except Exception as e:
            print(f"Unexpected error in update_servo: {e}")

    def publish_serial(self):
        a = " ".join(str(s) for s in servos)
        self.mediator.publish("serial", a)
        print(a)


if __name__ == "__main__":
    main = Main()
