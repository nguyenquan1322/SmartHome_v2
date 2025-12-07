"""Face Register - Simple & Clean"""
import cv2
import numpy as np
import os
import pickle
import face_recognition


class FaceRegister:
    def __init__(self, faces_dir="faces", encodings_file="encodings.pkl"):
        self.faces_dir = faces_dir
        self.encodings_file = encodings_file
        os.makedirs(faces_dir, exist_ok=True)
        
        self.known_encodings = []
        self.known_names = []
        self.load_encodings()
    
    def load_encodings(self):
        if os.path.exists(self.encodings_file):
            with open(self.encodings_file, "rb") as f:
                data = pickle.load(f)
                self.known_encodings = data.get("encodings", [])
                self.known_names = data.get("names", [])
    
    def save_encodings(self):
        with open(self.encodings_file, "wb") as f:
            pickle.dump({
                "encodings": self.known_encodings,
                "names": self.known_names
            }, f)
    
    def train_face_continuous(self, name, camera_manager, callback=None, cancel_flag=None):
        if not name or name.strip() == "":
            return False, "Name empty!"
        
        name = name.strip()
        if name in self.known_names:
            return False, f"'{name}' exists!"
        
        TARGET = 30
        encodings = []
        frame_count = 0
        
        print(f"\n[REGISTER] {name} - Xoay đầu chậm (~10s)")
        
        while len(encodings) < TARGET and frame_count < 300:
            if cancel_flag and cancel_flag.get('cancelled'):
                return False, "Cancelled"
            
            ret, frame = camera_manager.read_frame()
            if not ret:
                return False, "Camera error!"
            
            frame_count += 1
            progress = f"{len(encodings)}/{TARGET}"
            
            if frame_count % 3 != 0:
                if callback:
                    callback(len(encodings), TARGET, frame, None, progress)
                continue
            
            # Detect + encode
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            locs = face_recognition.face_locations(rgb, model="hog")
            
            if not locs:
                if callback:
                    callback(len(encodings), TARGET, frame, None, f"{progress} - No face")
                continue
            
            encs = face_recognition.face_encodings(rgb, locs)
            if encs:
                encodings.append(encs[0])
                
                # Location
                top, right, bottom, left = locs[0]
                loc = (left, top, right-left, bottom-top)
                
                if callback:
                    callback(len(encodings), TARGET, frame, loc, progress)
                
                if len(encodings) % 5 == 0:
                    print(f"  [{len(encodings)}/{TARGET}]")
        
        if len(encodings) < 10:
            return False, f"Not enough! ({len(encodings)})"
        
        # Save 15 encodings
        num = min(15, len(encodings))
        indices = np.linspace(0, len(encodings)-1, num, dtype=int)
        
        for idx in indices:
            self.known_encodings.append(encodings[idx])
            self.known_names.append(name)
        
        self.save_encodings()
        print(f"[OK] Saved {num} encodings")
        
        return True, f"✅ Registered '{name}'!"
    
    def delete_person(self, name):
        if name not in self.known_names:
            return False, "Not found!"
        
        indices = [i for i, n in enumerate(self.known_names) if n == name]
        for idx in reversed(indices):
            del self.known_encodings[idx]
            del self.known_names[idx]
        
        self.save_encodings()
        return True, f"Deleted '{name}'"
    
    def get_registered_names(self):
        return list(set(self.known_names))

