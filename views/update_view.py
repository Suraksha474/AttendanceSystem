import customtkinter as ctk
from views.base_view import BaseView

class UpdateView(BaseView):
    def __init__(self, master, controller):
        super().__init__(master, controller)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Back Button ---
        back_button = ctk.CTkButton(self, text="< Back to Dashboard", width=120, command=lambda: self.controller.show_frame("home"))
        back_button.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="nw")

        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.grid(row=1, column=0, sticky="nsew")
        content_frame.pack_propagate(False) # Prevent shrinking
        
        form_container = ctk.CTkFrame(content_frame, fg_color="transparent")
        form_container.pack(expand=True)
        
        ctk.CTkLabel(form_container, text="Update Student Details", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(0, 20))
        self.upd_id = ctk.CTkEntry(form_container, placeholder_text="Student ID to Update", width=300, height=35, corner_radius=8); self.upd_id.pack(pady=8)
        self.upd_name = ctk.CTkEntry(form_container, placeholder_text="New Name (optional)", width=300, height=35, corner_radius=8); self.upd_name.pack(pady=8)
        self.upd_dept = ctk.CTkEntry(form_container, placeholder_text="New Department (optional)", width=300, height=35, corner_radius=8); self.upd_dept.pack(pady=8)
        self.upd_year = ctk.CTkEntry(form_container, placeholder_text="New Year (optional)", width=300, height=35, corner_radius=8); self.upd_year.pack(pady=8)
        ctk.CTkButton(form_container, text="Update Details", command=self.controller.update_student, height=40, corner_radius=8).pack(pady=20)
        self.status_label = ctk.CTkLabel(form_container, text=""); self.status_label.pack()