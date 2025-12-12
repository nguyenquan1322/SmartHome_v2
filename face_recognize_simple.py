"""Face Recognition - Simple & Clean"""
import cv2
import numpy as np
import pickle
import os
import face_recognition
try:
    from PIL import Image as PILImage
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[WARN] PIL not available - install: pip install Pillow")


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
    
    # ===========================
    # FORCE TRUE RGB FOR DLIB
    # ===========================
    def to_true_rgb(self, frame):
        # 1) Ensure numpy uint8
        if not isinstance(frame, np.ndarray):
            return None
        if frame.dtype != np.uint8:
            frame = frame.astype(np.uint8)
        
        # 2) Fix OpenCV GRAY / BGRA / BAD BGR
        if len(frame.shape) == 2:
            # Gray → RGB
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
        elif len(frame.shape) == 3:
            if frame.shape[2] == 4:
                # BGRA → RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
            elif frame.shape[2] == 3:
                # BGR → RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            else:
                frame = frame[:, :, :3].copy()
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 3) Dlib chỉ nhận ảnh kiểu OWNDATA + contiguous
        frame = np.ascontiguousarray(frame, dtype=np.uint8)
        
        # 4) FINAL HARD FIX – TẠO ẢNH RGB MỚI 100%
        rgb_final = frame.copy()
        
        return rgb_final
    
    def process_frame(self, frame):
        # Validate frame
        if frame is None or frame.size == 0:
            return self.draw_faces(frame, []), []
        
        # ULTIMATE FIX: Save to file and load with face_recognition
        # This is the ONLY way dlib accepts 100%
        import tempfile
        import os
        
        try:
            # Save frame to temp file
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                tmp_path = tmp.name
            
            # Write BGR frame (OpenCV format)
            cv2.imwrite(tmp_path, frame)
            
            # Load with face_recognition - this creates dlib-compatible array
            rgb = face_recognition.load_image_file(tmp_path)
            
            # Delete temp file
            try:
                os.remove(tmp_path)
            except:
                pass
            
            # Resize for speed (0.5 is safe with load_image_file)
            small = cv2.resize(rgb, (0, 0), fx=0.5, fy=0.5)
            small = np.ascontiguousarray(small, dtype=np.uint8)
            
            # Face detection
            locations = face_recognition.face_locations(small, model="hog")
            
            # Scale back
            locations = [(t*2, r*2, b*2, l*2) for (t, r, b, l) in locations]
        except Exception as e:
            print(f"[ERROR] FINAL FAIL: {e}")
            self.history.append("Unknown")
            if len(self.history) > self.history_size:
                self.history.pop(0)
            return self.draw_faces(frame, []), []
        
        if not locations:
            self.history.append("Unknown")
            if len(self.history) > self.history_size:
                self.history.pop(0)
            return self.draw_faces(frame, []), []
        
        # Ensure locations are within frame bounds
        h, w = rgb.shape[:2]
        locations = [
            (max(0, min(t, h)), max(0, min(r, w)), 
             max(0, min(b, h)), max(0, min(l, w)))
            for (t, r, b, l) in locations
        ]
        
        try:
            encodings = face_recognition.face_encodings(rgb, locations)
        except Exception as e:
            print(f"[ERROR] Face encoding failed: {e}")
            self.history.append("Unknown")
            if len(self.history) > self.history_size:
                self.history.pop(0)
            return self.draw_faces(frame, []), []
        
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
    
    def _force_convert_to_rgb_uint8(self, frame):
        """Force convert frame to RGB uint8 - cứng rắn nhất có thể"""
        if frame is None or frame.size == 0:
            return None
        
        try:
            # Step 1: Ensure it's a numpy array
            if not isinstance(frame, np.ndarray):
                return None
            
            # Step 2: Convert to uint8 if needed
            if frame.dtype != np.uint8:
                # Clip values first if needed
                if frame.max() > 255 or frame.min() < 0:
                    frame = np.clip(frame, 0, 255)
                frame = frame.astype(np.uint8)
            
            # Step 3: Handle shape
            if len(frame.shape) == 2:
                # Grayscale -> RGB
                rgb = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
            elif len(frame.shape) == 3:
                if frame.shape[2] == 1:
                    # Single channel -> RGB
                    rgb = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
                elif frame.shape[2] == 3:
                    # Assume BGR -> RGB
                    try:
                        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    except:
                        # If conversion fails, try direct copy (might already be RGB)
                        rgb = frame.copy()
                elif frame.shape[2] == 4:
                    # RGBA -> RGB
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
                else:
                    # Unknown channels - extract first 3 channels
                    rgb = frame[:, :, :3].copy()
                    # Try BGR->RGB conversion
                    try:
                        rgb = cv2.cvtColor(rgb, cv2.COLOR_BGR2RGB)
                    except:
                        pass  # Assume already RGB
            else:
                return None
            
            # Step 4: Final validation and force uint8
            if rgb is None or len(rgb.shape) != 3 or rgb.shape[2] != 3:
                return None
            
            # Force uint8
            if rgb.dtype != np.uint8:
                rgb = rgb.astype(np.uint8)
            
            # Clip values to [0, 255]
            rgb = np.clip(rgb, 0, 255).astype(np.uint8)
            
            # CRITICAL FIX: Force create completely new array with correct layout
            # face_recognition is very picky about memory layout - create fresh array
            rgb_final = np.empty((rgb.shape[0], rgb.shape[1], 3), dtype=np.uint8)
            rgb_final[:, :, 0] = rgb[:, :, 0]
            rgb_final[:, :, 1] = rgb[:, :, 1]
            rgb_final[:, :, 2] = rgb[:, :, 2]
            
            # Final validation
            if rgb_final.dtype != np.uint8 or len(rgb_final.shape) != 3 or rgb_final.shape[2] != 3:
                return None
            
            # Verify it's truly contiguous
            if not rgb_final.flags['C_CONTIGUOUS']:
                rgb_final = np.ascontiguousarray(rgb_final, dtype=np.uint8)
            
            return rgb_final
            
        except Exception as e:
            print(f"[ERROR] Force convert failed: {e}, frame shape: {frame.shape if frame is not None else None}, dtype: {frame.dtype if frame is not None else None}")
            return None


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

