from deepface import DeepFace
import numpy as np

class FaceEngine:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.known_students = []
        self.model_name = 'ArcFace'
        self.detector_backend = 'retinaface'
        self.load_known_faces()

    def load_known_faces(self):
        self.known_students = self.db_manager.get_all_students()
        print(f"Loaded {len(self.known_students)} known faces from the database.")

    def generate_embedding(self, image):
        try:
            embedding_objs = DeepFace.represent(image, model_name=self.model_name, enforce_detection=True, detector_backend=self.detector_backend)
            if embedding_objs:
                return np.array(embedding_objs[0]['embedding'])
        except Exception as e:
            print(f"Could not generate embedding: {e}")
        return None

    def recognize_face(self, frame):
        recognized_name = "Unknown"
        try:
            for student in self.known_students:
                known_embedding = np.array(student['face_embedding'])
                if len(known_embedding) == 0: continue
                
                result = DeepFace.verify(frame, known_embedding.copy(), model_name=self.model_name, enforce_detection=False, detector_backend=self.detector_backend)
                
                if result['verified']:
                    recognized_name = student['name']
                    break
        except Exception:
            pass
        return recognized_name