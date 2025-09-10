import os
import pymongo
from dotenv import load_dotenv
from datetime import datetime
import bcrypt

class DBManager:
    def __init__(self):
        load_dotenv()
        uri = os.getenv("MONGO_DB_URI")
        if not uri:
            raise ValueError("MONGO_DB_URI not found in .env file!")
        
        self.client = pymongo.MongoClient(uri)
        self.db = self.client['FaceAttendanceDB']
        self.teacher_credentials = self.db['teacher_credentials']
        self.student_credentials = self.db['student_credentials']
        self.student_details = self.db['student_details']
        self.attendance_records = self.db['attendance_records']
        print("MongoDB Connected.")
        self.initialize_database()

    def _hash_password(self, password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    def _verify_password(self, password, hashed_password):
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

    def initialize_database(self):
        if self.teacher_credentials.count_documents({}) == 0:
            print("Database is empty. Initializing with default data...")
            
            teacher_user = "teacher_user"
            teacher_pass = "teacher123"
            self.teacher_credentials.insert_one({"username": teacher_user, "password": self._hash_password(teacher_pass).decode('utf-8')})
            print(f"-> Default Teacher created: {teacher_user} / {teacher_pass}")

            default_students = [
                {"id": "STU101", "name": "Arjun Sharma", "dept": "COMP", "year": 2, "user": "arjun", "pass": "password123"},
                {"id": "STU102", "name": "Priya Singh", "dept": "IT", "year": 3, "user": "priya", "pass": "password123"}
            ]
            for student in default_students:
                self.student_credentials.insert_one({
                    "student_id": student["id"], "username": student["user"], "password": self._hash_password(student["pass"]).decode('utf-8')
                })
                self.student_details.insert_one({
                    "student_id": student["id"], "name": student["name"], "department": student["dept"], "year": student["year"],
                    "face_embedding": [], "registered_at": datetime.utcnow()
                })
                print(f"-> Default Student created: {student['user']} / {student['pass']}")
            print("Database initialization complete.")

    def verify_user(self, username, password):
        teacher = self.teacher_credentials.find_one({"username": username})
        if teacher and self._verify_password(password, teacher.get('password', '')):
            return 'teacher'
        
        student = self.student_credentials.find_one({"username": username})
        if student and self._verify_password(password, student.get('password', '')):
            return 'student'
        return None

    def add_student(self, student_id, name, department, year, username, password, face_embedding):
        if self.student_credentials.find_one({"$or": [{"student_id": student_id}, {"username": username}]}):
            return "user_exists"
        
        hashed_password = self._hash_password(password)
        embedding_list = face_embedding.tolist()

        self.student_credentials.insert_one({
            "student_id": student_id, "username": username, "password": hashed_password.decode('utf-8')
        })
        self.student_details.insert_one({
            "student_id": student_id, "name": name, "department": department, "year": int(year),
            "face_embedding": embedding_list, "registered_at": datetime.utcnow()
        })
        return "success"

    def get_all_students(self):
        return list(self.student_details.find({}, {"_id": 0, "name": 1, "face_embedding": 1}))

    def update_student_details(self, student_id, new_data):
        result = self.student_details.update_one({"student_id": student_id}, {"$set": new_data})
        return result.modified_count > 0

    def log_attendance(self, name):
        today_str = datetime.now().strftime("%Y-%m-%d")
        if not self.attendance_records.find_one({"name": name, "date": today_str}):
            self.attendance_records.insert_one({"name": name, "timestamp": datetime.now(), "date": today_str})
            return True
        return False