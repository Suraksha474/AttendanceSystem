import customtkinter as ctk
from PIL import Image
import cv2
import threading
from deepface import DeepFace
from db_manager import DBManager
from face_engine import FaceEngine

class LoginWindow(ctk.CTk):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.title("Login")
        self.geometry("350x300")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.frame = ctk.CTkFrame(self)
        self.frame.pack(pady=20, padx=60, fill="both", expand=True)
        self.label = ctk.CTkLabel(self.frame, text="Login", font=ctk.CTkFont(size=20, weight="bold"))
        self.label.pack(pady=12, padx=10)
        self.username_entry = ctk.CTkEntry(self.frame, placeholder_text="Username")
        self.username_entry.pack(pady=12, padx=10)
        self.password_entry = ctk.CTkEntry(self.frame, placeholder_text="Password", show="*")
        self.password_entry.pack(pady=12, padx=10)
        self.login_button = ctk.CTkButton(self.frame, text="Login", command=self.login)
        self.login_button.pack(pady=12, padx=10)
        self.status_label = ctk.CTkLabel(self.frame, text="")
        self.status_label.pack(pady=12, padx=10)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.db_manager.verify_user(username, password)
        if role:
            print("--- DEBUG: Login successful. Destroying login window...")
            self.destroy()
            print("--- DEBUG: Creating main application window...")
            main_app_root = ctk.CTk()
            UIManager(main_app_root, role)
            print("--- DEBUG: Starting main application loop...")
            main_app_root.mainloop()
            print("--- DEBUG: Main application loop has ended.")
        else:
            self.status_label.configure(text="Invalid username or password", text_color="red")

class UIManager:
    def __init__(self, root, role):
        self.root = root
        self.role = role
        self.root.title("Face Attendance System")
        self.root.geometry("1200x700")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        print("--- DEBUG: UIManager __init__ started.")

        self.db_manager = DBManager()
        self.face_engine = FaceEngine(self.db_manager)
        self.cap = None
        self.is_running = False
        self.captured_embedding = None

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
        self.frames = {}
        
        print("--- DEBUG: Initializing UI frames...")
        self.create_frames()
        print("--- DEBUG: UI frames created. Showing home screen...")
        self.show_frame("home")
        print("--- DEBUG: UIManager __init__ finished.")

    def create_frames(self):
        # ... (This function is unchanged from the last full version)
        home_frame = ctk.CTkFrame(self.root)
        self.frames["home"] = home_frame
        home_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        home_frame.grid_columnconfigure(0, weight=1)
        title = ctk.CTkLabel(home_frame, text=f"Welcome, {self.role.capitalize()}!", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=40)
        buttons_frame = ctk.CTkFrame(home_frame, fg_color="transparent")
        buttons_frame.pack(pady=20, padx=20, fill="x", expand=True)
        buttons_frame.grid_columnconfigure((0, 1, 2), weight=1)
        ctk.CTkButton(buttons_frame, text="Register New Student", height=50, command=lambda: self.show_frame("register")).grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        ctk.CTkButton(buttons_frame, text="Update Student Details", height=50, command=lambda: self.show_frame("update")).grid(row=0, column=1, padx=20, pady=20, sticky="ew")
        att_btn_text = "Start Attendance" if self.role == 'teacher' else "Start Demo Session"
        ctk.CTkButton(buttons_frame, text=att_btn_text, height=50, command=lambda: self.show_frame("attendance")).grid(row=0, column=2, padx=20, pady=20, sticky="ew")
        for name in ["register", "update", "attendance"]:
            frame = ctk.CTkFrame(self.root)
            frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
            self.frames[name] = frame
            ctk.CTkButton(frame, text="< Back to Home", width=120, command=lambda: self.show_frame("home")).place(x=20, y=20)
        self.setup_registration_frame()
        self.setup_update_frame()
        self.setup_attendance_frame()

    def show_frame(self, frame_name):
        self.stop_video_feed()
        for frame in self.frames.values():
            frame.grid_remove()
        self.frames[frame_name].grid()
        if frame_name in ["register", "attendance"]:
            self.start_video_feed(frame_name)

    def setup_registration_frame(self):
        # ... (This function is unchanged)
        frame = self.frames["register"]
        left = ctk.CTkFrame(frame); left.pack(side="left", fill="both", expand=True, padx=20, pady=(80, 20))
        right = ctk.CTkFrame(frame); right.pack(side="right", fill="y", padx=20, pady=(80, 20))
        self.reg_video_label = ctk.CTkLabel(left, text=""); self.reg_video_label.pack(padx=10, pady=10)
        ctk.CTkLabel(right, text="Register New Student", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        self.reg_id = ctk.CTkEntry(right, placeholder_text="Student ID", width=250); self.reg_id.pack(pady=6)
        self.reg_name = ctk.CTkEntry(right, placeholder_text="Student Name", width=250); self.reg_name.pack(pady=6)
        self.reg_dept = ctk.CTkEntry(right, placeholder_text="Department", width=250); self.reg_dept.pack(pady=6)
        self.reg_year = ctk.CTkEntry(right, placeholder_text="Year", width=250); self.reg_year.pack(pady=6)
        self.reg_user = ctk.CTkEntry(right, placeholder_text="Login Username", width=250); self.reg_user.pack(pady=6)
        self.reg_pass = ctk.CTkEntry(right, placeholder_text="Login Password", show="*", width=250); self.reg_pass.pack(pady=6)
        ctk.CTkButton(right, text="Capture Face", command=self.capture_face).pack(pady=15, fill="x")
        ctk.CTkButton(right, text="Save Student", command=self.register_student, fg_color="green").pack(pady=10, fill="x")
        self.reg_status = ctk.CTkLabel(right, text=""); self.reg_status.pack(pady=10)

    def setup_update_frame(self):
        # ... (This function is unchanged)
        frame = self.frames["update"]
        ctk.CTkLabel(frame, text="Update Student Details", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(80, 20))
        self.upd_id = ctk.CTkEntry(frame, placeholder_text="Student ID to Update", width=300); self.upd_id.pack(pady=6)
        self.upd_name = ctk.CTkEntry(frame, placeholder_text="New Name (optional)", width=300); self.upd_name.pack(pady=6)
        self.upd_dept = ctk.CTkEntry(frame, placeholder_text="New Department (optional)", width=300); self.upd_dept.pack(pady=6)
        self.upd_year = ctk.CTkEntry(frame, placeholder_text="New Year (optional)", width=300); self.upd_year.pack(pady=6)
        ctk.CTkButton(frame, text="Update Details", command=self.update_student).pack(pady=20)
        self.upd_status = ctk.CTkLabel(frame, text=""); self.upd_status.pack()

    def setup_attendance_frame(self):
        # ... (This function is unchanged)
        frame = self.frames["attendance"]
        self.att_video_label = ctk.CTkLabel(frame, text=""); self.att_video_label.pack(expand=True, padx=10, pady=(80, 10))
        ctk.CTkButton(frame, text="Stop Session", command=self.stop_video_feed, fg_color="red").pack(pady=10, side="bottom")

    def capture_face(self):
        if self.cap is None or not self.cap.isOpened():
             self.reg_status.configure(text="Camera not available.", text_color="red"); return
        ret, frame = self.cap.read()
        if ret:
            embedding = self.face_engine.generate_embedding(frame)
            if embedding is not None:
                self.captured_embedding = embedding
                self.reg_status.configure(text="Face captured successfully!", text_color="lightgreen")
            else:
                self.reg_status.configure(text="No face detected. Try again.", text_color="orange")

    def register_student(self):
        if self.captured_embedding is None:
            self.reg_status.configure(text="Please capture a face first.", text_color="orange"); return
        student_id = self.reg_id.get(); name = self.reg_name.get(); dept = self.reg_dept.get()
        year = self.reg_year.get(); user = self.reg_user.get(); password = self.reg_pass.get()
        if not all([student_id, name, dept, year, user, password]):
            self.reg_status.configure(text="All text fields are required.", text_color="orange"); return
        result = self.db_manager.add_student(student_id, name, dept, year, user, password, self.captured_embedding)
        if result == "success":
            self.reg_status.configure(text=f"Student {name} registered!", text_color="lightgreen")
            self.face_engine.load_known_faces(); self.captured_embedding = None
        elif result == "user_exists":
            self.reg_status.configure(text="Student ID or Username already exists.", text_color="orange")

    def update_student(self):
        student_id = self.upd_id.get()
        if not student_id:
            self.upd_status.configure(text="Student ID is required.", text_color="orange"); return
        new_data = {}
        if self.upd_name.get(): new_data['name'] = self.upd_name.get()
        if self.upd_dept.get(): new_data['department'] = self.upd_dept.get()
        if self.upd_year.get(): new_data['year'] = self.upd_year.get()
        if not new_data:
            self.upd_status.configure(text="No new data to update.", text_color="yellow"); return
        if self.db_manager.update_student_details(student_id, new_data):
            self.upd_status.configure(text="Details updated successfully.", text_color="lightgreen")
            self.face_engine.load_known_faces()
        else:
            self.upd_status.configure(text="Could not find student.", text_color="orange")

    def start_video_feed(self, mode):
        if self.cap is None:
            self.cap = cv2.VideoCapture(0)
        if not self.is_running and self.cap.isOpened():
            self.is_running = True
            self.video_thread = threading.Thread(target=self.video_loop, args=(mode,), daemon=True)
            self.video_thread.start()

    def stop_video_feed(self):
        self.is_running = False

    def video_loop(self, mode):
        is_demo = self.role == 'student' if mode == "attendance" else False
        video_label = self.reg_video_label if mode == "register" else self.att_video_label
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret: break
            display_frame = frame.copy()
            if mode == "attendance":
                try:
                    faces = DeepFace.extract_faces(frame, detector_backend=self.face_engine.detector_backend, enforce_detection=False)
                    for face_data in faces:
                        if face_data['confidence'] > 0.9:
                            x, y, w, h = face_data['facial_area'].values()
                            name = self.face_engine.recognize_face(frame[y:y+h, x:x+w])
                            color = (0, 0, 255) if name == "Unknown" else (0, 255, 0)
                            cv2.rectangle(display_frame, (x, y), (x+w, y+h), color, 2)
                            cv2.putText(display_frame, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
                            if name != "Unknown" and not is_demo:
                                self.db_manager.log_attendance(name)
                except: pass
            img = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img)
            imgtk = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(640, 480))
            video_label.configure(image=imgtk)
            video_label.image = imgtk
        video_label.configure(image=None)

    def on_closing(self):
        self.stop_video_feed()
        if self.cap is not None:
            self.cap.release()
        self.root.destroy()