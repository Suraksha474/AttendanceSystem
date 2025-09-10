import customtkinter as ctk
from views.base_view import BaseView

class PlaceholderView(BaseView):
    def __init__(self, master, controller, message="Feature coming soon!"):
        super().__init__(master, controller)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=0, column=0)

        label = ctk.CTkLabel(content, text=message, font=ctk.CTkFont(size=24, weight="bold"))
        label.pack(pady=20)
        
        back_button = ctk.CTkButton(content, text="< Back to Dashboard",
                                    command=lambda: self.controller.show_frame("home"))
        back_button.pack(pady=20)