"""Face Recognition - Simple & Clean"""
import cv2
import numpy as np
import pickle
import os
import face_recognition


class FaceRecognizer:
    def __init__(self, encodings_file="encodings.pkl", tolerance=0.45):
        self.encodings_file = encodings_file
        self.tolerance = tolerance
        self.known_encodings = []
        self.known_names = []
        self.load_encodings()
        
        # Voting
        self.history = []
        self.history_size = 5
        self.min_votes = 3
        
        print(f"[OK] Loaded {len(self.known_names)} faces, tolerance={tolerance}")
    
    def load_encodings(self):
        if os.path.exists(self.encodings_file):
            with open(self.encodings_file, "rb") as f:
                data = pickle.load(f)
                self.known_encodings = data.get("encodings", [])
                self.known_names = data.get("names", [])
    
    def process_frame(self, frame):
        # Convert BGR to RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Resize for speed (giảm xuống 0.2 để nhanh hơn cho 60 FPS)
        small = cv2.resize(rgb, (0, 0), fx=0.2, fy=0.2)
        
        # Detect + encode
        locations = face_recognition.face_locations(small, model="hog")
        
        if not locations:
            self.history.append("Unknown")
            if len(self.history) > self.history_size:
                self.history.pop(0)
            return self.draw_faces(frame, []), []
        
        # Scale back (từ 0.2 lên 5x)
        locations = [(t*5, r*5, b*5, l*5) for (t, r, b, l) in locations]
        encodings = face_recognition.face_encodings(rgb, locations)
        
        faces = []
        for (top, right, bottom, left), encoding in zip(locations, encodings):
            name = "Unknown"
            
            if self.known_encodings:
                distances = face_recognition.face_distance(self.known_encodings, encoding)
                
                # Group by name
                name_dists = {}
                for idx, dist in enumerate(distances):
                    n = self.known_names[idx]
                    if n not in name_dists:
                        name_dists[n] = []
                    name_dists[n].append(dist)
                
                # Find best
                best_name = None
                best_dist = float('inf')
                for n, dists in name_dists.items():
                    avg = np.mean(dists)
                    if avg < best_dist and avg < self.tolerance:
                        best_dist = avg
                        best_name = n
                
                if best_name:
                    name = best_name
            
            faces.append({
                "name": name,
                "location": (left, top, right-left, bottom-top)
            })
        
        # Voting
        detected = faces[0]["name"] if faces else "Unknown"
        self.history.append(detected)
        if len(self.history) > self.history_size:
            self.history.pop(0)
        
        # Count votes
        final_name = "Unknown"
        if len(self.history) >= self.min_votes:
            counts = {}
            for n in self.history:
                counts[n] = counts.get(n, 0) + 1
            winner, votes = max(counts.items(), key=lambda x: x[1])
            if votes >= self.min_votes and winner != "Unknown":
                final_name = winner
                print(f"[{final_name}] {votes}/{self.history_size} votes")
        
        # Update faces
        for f in faces:
            if f["name"] != "Unknown":
                f["name"] = final_name
        
        return self.draw_faces(frame, faces), faces
    
    def draw_faces(self, frame, faces):
        for f in faces:
            name = f["name"]
            x, y, w, h = f["location"]
            
            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            
            # Label
            cv2.rectangle(frame, (x, y-25), (x+w, y), color, cv2.FILLED)
            cv2.putText(frame, name, (x+5, y-5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame


if __name__ == "__main__":
    recognizer = FaceRecognizer()
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        processed, _ = recognizer.process_frame(frame)
        cv2.imshow("Face Recognition - Press 'q' to quit", processed)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

