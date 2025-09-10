import customtkinter as ctk
from PIL import Image
import cv2
import threading
from deepface import DeepFace
from db_manager import DBManager
from face_engine import FaceEngine
import os

from views.home_view import HomeView
from views.registration_view import RegistrationView
from views.update_view import UpdateView
from views.attendance_view import AttendanceView
from views.placeholder_view import PlaceholderView

class LoginWindow(ctk.CTk):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.setup_login_ui()

    def setup_login_ui(self):
        for widget in self.winfo_children(): widget.destroy()
        self.title("Attendance System - Login")
        self.geometry("400x380")
        self.login_frame = ctk.CTkFrame(self, corner_radius=15)
        self.login_frame.pack(pady=40, padx=40, fill="both", expand=True)
        label = ctk.CTkLabel(self.login_frame, text="Login", font=ctk.CTkFont(size=28, weight="bold"))
        label.pack(pady=30, padx=10)
        username_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Username", width=250, height=40, corner_radius=10)
        username_entry.pack(pady=12, padx=10)
        password_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Password", show="*", width=250, height=40, corner_radius=10)
        password_entry.pack(pady=12, padx=10)
        self.login_button = ctk.CTkButton(self.login_frame, text="Login", command=lambda: self.login(username_entry, password_entry, status_label), width=250, height=40, corner_radius=10, font=ctk.CTkFont(weight="bold"))
        self.login_button.pack(pady=20, padx=10)
        status_label = ctk.CTkLabel(self.login_frame, text="")
        status_label.pack(pady=10, padx=10)

    def login(self, username_entry, password_entry, status_label):
        self.login_button.configure(state="disabled", text="Logging In...")
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        role = self.db_manager.verify_user(username, password)
        if role:
            # Pass username to the transition function
            self.after(50, lambda: self.transition_to_main_app(role, username))
        else:
            status_label.configure(text="Invalid username or password", text_color="#FF5555")
            self.login_button.configure(state="normal", text="Login")

    def transition_to_main_app(self, role, username):
        self.login_frame.destroy()
        self.geometry("1280x720")
        self.title("Face Attendance System")
        self.eval('tk::PlaceWindow . center')
        # Pass username to the UIManager
        UIManager(self, role, username)

class UIManager:
    def __init__(self, root, role, username):
        self.root = root
        self.role = role
        self.username = username # Store the username
        self.db_manager = DBManager()
        self.face_engine = FaceEngine(self.db_manager)
        self.cap = None
        self.video_thread = None
        self.is_running = False
        self.captured_embedding = None
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self.main_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.main_frame.grid(row=0, column=0, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.views = {}
        view_map = { 
            "home": HomeView, "register": RegistrationView, "update": UpdateView, "attendance": AttendanceView,
            "view_attendance": (PlaceholderView, {"message": "View Attendance feature coming soon!"})
        }
        for name, view_info in view_map.items():
            ViewClass, kwargs = (view_info, {}) if not isinstance(view_info, tuple) else view_info
            view = ViewClass(self.main_frame, self, **kwargs)
            self.views[name] = view
            view.grid(row=0, column=0, sticky="nsew")
        
        self.show_frame("home")

    def logout(self):
        self.stop_video_feed()
        if self.cap:
            self.cap.release()
            self.cap = None
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.setup_login_ui()

    # ... (The rest of the UIManager class is the same as the previous working version) ...
    def show_frame(self, frame_name):
        self.stop_video_feed()
        for name, view in self.views.items():
            if name == frame_name:
                view.grid()
            else:
                view.grid_remove()

    def toggle_camera(self, mode):
        if self.is_running:
            self.stop_video_feed()
        else:
            self.start_video_feed(mode)

    def start_video_feed(self, mode):
        if self.is_running: return
        if self.cap is None: self.cap = cv2.VideoCapture(0)
        self.is_running = True
        self.video_thread = threading.Thread(target=self.video_loop, args=(mode,), daemon=True)
        self.video_thread.start()
        
        if mode == 'register':
            reg_view = self.views['register']
            reg_view.camera_toggle_button.configure(text="Close Camera", fg_color="#D32F2F", hover_color="#B71C1C")
        elif mode == 'attendance':
            att_view = self.views['attendance']
            att_view.session_toggle_button.grid_forget()
            att_view.video_label.grid(row=0, column=0, sticky="nsew")
            att_view.session_toggle_button.configure(text="Stop Session", fg_color="#D32F2F", hover_color="#B71C1C")
            att_view.session_toggle_button.grid(row=1, column=0, pady=10)
            att_view.back_button.lift()

    def stop_video_feed(self):
        if not self.is_running: return
        self.is_running = False
        if self.video_thread is not None:
             self.video_thread.join(timeout=0.2)
        
        default_fg = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        default_hover = ctk.ThemeManager.theme["CTkButton"]["hover_color"]

        if 'register' in self.views:
            reg_view = self.views['register']
            reg_view.camera_toggle_button.configure(text="Start Camera", fg_color=default_fg, hover_color=default_hover)
            reg_view.video_label.configure(image=None, text="Camera is off")
        if 'attendance' in self.views:
            att_view = self.views['attendance']
            att_view.video_label.grid_forget()
            att_view.session_toggle_button.grid_forget()
            att_view.session_toggle_button.configure(text="Start Session", fg_color=default_fg, hover_color=default_hover)
            att_view.session_toggle_button.grid(row=0, column=0)

    def capture_face(self):
        reg_view = self.views['register']
        if not self.is_running or self.cap is None or not self.cap.isOpened():
             reg_view.status_label.configure(text="Please start the camera first.", text_color="#FFA500")
             return
        ret, frame = self.cap.read()
        if ret:
            embedding = self.face_engine.generate_embedding(frame)
            if embedding is not None:
                self.captured_embedding = embedding
                reg_view.status_label.configure(text="Face captured successfully!", text_color="#50C878")
            else:
                reg_view.status_label.configure(text="No face detected. Try again.", text_color="#FFA500")

    def register_student(self):
        reg_view = self.views['register']
        if self.captured_embedding is None:
            reg_view.status_label.configure(text="Please capture a face first.", text_color="#FFA500"); return
        student_id = reg_view.reg_id.get(); name = reg_view.reg_name.get(); dept = reg_view.reg_dept.get()
        year = reg_view.reg_year.get(); user = reg_view.reg_user.get(); password = reg_view.reg_pass.get()
        if not all([student_id, name, dept, year, user, password]):
            reg_view.status_label.configure(text="All text fields are required.", text_color="#FFA500"); return
        result = self.db_manager.add_student(student_id, name, dept, year, user, password, self.captured_embedding)
        if result == "success":
            reg_view.status_label.configure(text=f"Student {name} registered!", text_color="#50C878")
            self.face_engine.load_known_faces(); self.captured_embedding = None
        elif result == "user_exists":
            reg_view.status_label.configure(text="Student ID or Username already exists.", text_color="#FFA500")

    def update_student(self):
        upd_view = self.views['update']
        student_id = upd_view.upd_id.get()
        if not student_id:
            upd_view.status_label.configure(text="Student ID is required.", text_color="#FFA500"); return
        new_data = {}
        if upd_view.upd_name.get(): new_data['name'] = upd_view.upd_name.get()
        if upd_view.upd_dept.get(): new_data['department'] = upd_view.upd_dept.get()
        if upd_view.upd_year.get(): new_data['year'] = upd_view.upd_year.get()
        if not new_data:
            upd_view.status_label.configure(text="No new data to update.", text_color="#FFFF00"); return
        if self.db_manager.update_student_details(student_id, new_data):
            upd_view.status_label.configure(text="Details updated successfully.", text_color="#50C878")
            self.face_engine.load_known_faces()
        else:
            upd_view.status_label.configure(text="Could not find student.", text_color="#FFA500")

    def video_loop(self, mode):
        is_demo = self.role == 'student' if mode == "attendance" else False
        video_label = self.views[mode].video_label
        while self.is_running:
            if not self.cap or not self.cap.isOpened(): break
            ret, frame = self.cap.read()
            if not ret: continue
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
                            if name != "Unknown" and not is_demo: self.db_manager.log_attendance(name)
                except Exception: pass
            img = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img)
            if video_label.winfo_width() > 1 and video_label.winfo_height() > 1:
                img_pil.thumbnail((video_label.winfo_width(), video_label.winfo_height()))
                imgtk = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(img_pil.width, img_pil.height))
                video_label.configure(image=imgtk, text="")
                video_label.image = imgtk
        
        if mode == 'register':
            self.views['register'].video_label.configure(image=None, text="Camera is off")
        elif mode == 'attendance':
             self.views['attendance'].video_label.configure(image=None, text="")

    def on_closing(self):
        self.is_running = False
        if self.cap is not None:
            self.cap.release()
        self.root.destroy()