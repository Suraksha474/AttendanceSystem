import customtkinter as ctk
from views.base_view import BaseView

class AttendanceView(BaseView):
    def __init__(self, master, controller):
        super().__init__(master, controller)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Back Button ---
        self.back_button = ctk.CTkButton(self, text="< Back to Dashboard", width=120, command=lambda: self.controller.show_frame("home"))
        self.back_button.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="nw")

        # --- Content Frame ---
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        self.video_label = ctk.CTkLabel(self.content_frame, text="")
        self.session_toggle_button = ctk.CTkButton(self.content_frame, text="Start Session", command=lambda: self.controller.toggle_camera('attendance'), font=ctk.CTkFont(size=18, weight="bold"), height=50, corner_radius=10)
        self.session_toggle_button.grid(row=0, column=0)