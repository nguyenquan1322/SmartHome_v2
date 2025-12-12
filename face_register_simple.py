"""Face Register - Simple & Clean"""
import cv2
import numpy as np
import os
import pickle
import face_recognition
try:
    from PIL import Image as PILImage
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[WARN] PIL not available - install: pip install Pillow")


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
            if not ret or frame is None:
                return False, "Camera error!"
            
            # ULTIMATE FIX: Save to file and load with face_recognition
            import tempfile
            import os
            
            try:
                # Save frame to temp file
                with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp:
                    tmp_path = tmp.name
                
                # Write BGR frame (OpenCV format)
                cv2.imwrite(tmp_path, frame)
                
                # Load with face_recognition - dlib-compatible
                rgb = face_recognition.load_image_file(tmp_path)
                
                # Delete temp file
                try:
                    os.remove(tmp_path)
                except:
                    pass
            except Exception as e:
                print(f"[ERROR] File conversion failed: {e}")
                frame_count += 1
                continue
            
            frame_count += 1
            progress = f"{len(encodings)}/{TARGET}"
            
            if frame_count % 3 != 0:
                if callback:
                    callback(len(encodings), TARGET, frame, None, progress)
                continue
            
            # Detect + encode
            try:
                # Face detection - simple method
                locs = face_recognition.face_locations(rgb, model="hog")
            except Exception as e:
                if callback:
                    callback(len(encodings), TARGET, frame, None, f"{progress} - Error")
                continue
            
            if not locs:
                if callback:
                    callback(len(encodings), TARGET, frame, None, f"{progress} - No face")
                continue
            
            try:
                encs = face_recognition.face_encodings(rgb, locs)
            except Exception as e:
                print(f"[ERROR] Face encoding failed in register: {e}")
                if callback:
                    callback(len(encodings), TARGET, frame, None, f"{progress} - Error")
                continue
            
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
    
    def _validate_and_convert_frame(self, frame):
        """Force convert frame sang RGB uint8 - cứng rắn nhất có thể"""
        if frame is None or frame.size == 0:
            return None
        
        try:
            # Step 1: Ensure it's a numpy array
            if not isinstance(frame, np.ndarray):
                return None
            
            # Step 2: Normalize to [0, 255] range first
            if frame.dtype == np.float32 or frame.dtype == np.float64:
                # Float image - normalize to [0, 255]
                if frame.max() <= 1.0:
                    frame = (frame * 255).astype(np.uint8)
                else:
                    frame = np.clip(frame, 0, 255).astype(np.uint8)
            elif frame.dtype != np.uint8:
                # Other integer types
                if frame.max() > 255 or frame.min() < 0:
                    frame = np.clip(frame, 0, 255)
                frame = frame.astype(np.uint8)
            
            # Step 3: Handle shape - try multiple conversion methods
            rgb = None
            
            if len(frame.shape) == 2:
                # Grayscale -> RGB
                try:
                    rgb = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
                except:
                    # Manual conversion if cv2 fails
                    rgb = np.stack([frame, frame, frame], axis=2)
            elif len(frame.shape) == 3:
                if frame.shape[2] == 1:
                    # Single channel -> RGB
                    try:
                        rgb = cv2.cvtColor(frame, cv2.COLOR_GRAY2RGB)
                    except:
                        rgb = np.repeat(frame, 3, axis=2)
                elif frame.shape[2] == 3:
                    # 3 channels - try BGR->RGB
                    try:
                        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    except Exception as e1:
                        # If BGR conversion fails, try direct copy
                        try:
                            rgb = frame.copy()
                            # Verify it's valid RGB by checking values
                            if rgb.max() > 255 or rgb.min() < 0:
                                rgb = np.clip(rgb, 0, 255).astype(np.uint8)
                        except Exception as e2:
                            print(f"[ERROR] Both BGR conversion and copy failed: {e1}, {e2}")
                            return None
                elif frame.shape[2] == 4:
                    # RGBA -> RGB
                    try:
                        rgb = cv2.cvtColor(frame, cv2.COLOR_BGRA2RGB)
                    except:
                        # Manual conversion: extract RGB channels
                        rgb = frame[:, :, :3].copy()
                        try:
                            rgb = cv2.cvtColor(rgb, cv2.COLOR_BGR2RGB)
                        except:
                            pass  # Assume already RGB
                else:
                    # Unknown channels - extract first 3 channels
                    rgb = frame[:, :, :3].copy()
                    try:
                        rgb = cv2.cvtColor(rgb, cv2.COLOR_BGR2RGB)
                    except:
                        pass  # Assume already RGB
            else:
                return None
            
            # Step 4: Final validation and force uint8
            if rgb is None:
                return None
            
            if len(rgb.shape) != 3 or rgb.shape[2] != 3:
                return None
            
            # Force uint8 and clip
            if rgb.dtype != np.uint8:
                rgb = rgb.astype(np.uint8)
            
            # Ensure values are in [0, 255]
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
            print(f"[ERROR] Force convert failed: {e}")
            import traceback
            traceback.print_exc()
            return None

