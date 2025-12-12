import tkinter as tk
from tkinter import ttk

from mediator import Mediator

class SliderComponent:
    """
    A class to create a reusable slider and label component.
    It encapsulates its UI elements within its own frame.
    """
    def __init__(self, parent_frame: tk.Widget, mediator: Mediator, topic: str, min_val: float, max_val: float, label_text: str):
        self.mediator = mediator
        self.topic = topic  # Corrected from self.topic - topic
        self.min_val = min_val
        self.max_val = max_val
        self.label_text = label_text

        # 1. Create a frame to hold all components, making the component reusable
        self.frame = ttk.Frame(parent_frame, padding="10 10 10 10")
        self.frame.pack(side=tk.LEFT, padx=5, pady=5, fill=tk.BOTH, expand=True)

        # 2. Set up the Tkinter variable and Label
        self.slider_value = tk.DoubleVar()
        self.slider_value.set(min_val) 

        self.value_label = tk.Label(
            self.frame,
            text=f"{self.label_text}: {self.slider_value.get():.2f}",
            font=("Arial", 10)
        )
        self.value_label.pack(pady=(0, 5))

        # 3. Create the Slider (ttk.Scale widget)
        self.slider = ttk.Scale(
            self.frame,
            from_=min_val,
            to=max_val,
            orient='horizontal',
            variable=self.slider_value,
            command=self.update_component
        )
        self.slider.pack(pady=5, padx=10, fill='x')

    def update_component(self, *args):
        """
        Method called when the slider is moved. Updates the label and publishes
        the data to the Mediator.
        """
        current_value = self.slider_value.get()
        # Publish the value as a string (or other appropriate format for serial)
        self.mediator.publish(self.topic, str(int(current_value)))

        # Update the text of the label widget
        self.value_label.config(text=f"{self.label_text}: {current_value:.2f}")
