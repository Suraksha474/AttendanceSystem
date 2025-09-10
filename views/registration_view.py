import customtkinter as ctk
from views.base_view import BaseView

class RegistrationView(BaseView):
    def __init__(self, master, controller):
        super().__init__(master, controller)

        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1) # Allow video frame to expand

        # --- Back Button ---
        back_button = ctk.CTkButton(self, text="< Back to Dashboard", width=120, command=lambda: self.controller.show_frame("home"))
        back_button.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="nw")

        # Left side for video feed
        video_frame = ctk.CTkFrame(self)
        video_frame.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")
        self.video_label = ctk.CTkLabel(video_frame, text="Camera is off")
        self.video_label.pack(expand=True)

        # Right side for input fields
        form_frame = ctk.CTkFrame(self, fg_color="transparent")
        form_frame.grid(row=1, column=1, padx=20, pady=20, sticky="nsew")
        
        ctk.CTkLabel(form_frame, text="Register New Student", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        self.reg_id = ctk.CTkEntry(form_frame, placeholder_text="Student ID", width=250, height=35, corner_radius=8); self.reg_id.pack(pady=8)
        self.reg_name = ctk.CTkEntry(form_frame, placeholder_text="Student Name", width=250, height=35, corner_radius=8); self.reg_name.pack(pady=8)
        self.reg_dept = ctk.CTkEntry(form_frame, placeholder_text="Department", width=250, height=35, corner_radius=8); self.reg_dept.pack(pady=8)
        self.reg_year = ctk.CTkEntry(form_frame, placeholder_text="Year", width=250, height=35, corner_radius=8); self.reg_year.pack(pady=8)
        self.reg_user = ctk.CTkEntry(form_frame, placeholder_text="Login Username", width=250, height=35, corner_radius=8); self.reg_user.pack(pady=8)
        self.reg_pass = ctk.CTkEntry(form_frame, placeholder_text="Login Password", show="*", width=250, height=35, corner_radius=8); self.reg_pass.pack(pady=8)
        
        self.camera_toggle_button = ctk.CTkButton(form_frame, text="Start Camera", command=lambda: self.controller.toggle_camera('register'), height=40, corner_radius=8)
        self.camera_toggle_button.pack(pady=(15, 8), fill="x")
        ctk.CTkButton(form_frame, text="Capture Face", command=self.controller.capture_face, height=40, corner_radius=8).pack(pady=8, fill="x")
        ctk.CTkButton(form_frame, text="Save Student", command=self.controller.register_student, fg_color="#2FA572", hover_color="#1F7D55", height=40, corner_radius=8).pack(pady=8, fill="x")
        self.status_label = ctk.CTkLabel(form_frame, text=""); self.status_label.pack(pady=10)