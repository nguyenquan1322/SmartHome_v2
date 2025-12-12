"""Camera Manager - UNIVERSAL FIX for DSHOW/MSMF + YUY2 + dlib"""
import cv2
import numpy as np


class CameraManager:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.cap = None
        self.available_cameras = []

    # ============================================================
    # TÌM CAMERA
    # ============================================================
    def detect_available_cameras(self, max_cameras=10):
        self.available_cameras = []
        for i in range(max_cameras):

            # Try DSHOW
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if not cap.isOpened():
                # Try MSMF
                cap = cv2.VideoCapture(i, cv2.CAP_MSMF)

            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    self.available_cameras.append(i)
            cap.release()

        print(f"[INFO] Found cameras: {self.available_cameras}")
        return self.available_cameras

    # ============================================================
    # MỞ CAMERA + FIX FORMAT
    # ============================================================
    def open_camera(self, camera_index=None):
        if camera_index is not None:
            self.camera_index = camera_index

        # Try DSHOW
        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)

        if not self.cap.isOpened():
            print("[WARN] DSHOW failed → fallback to MSMF")
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_MSMF)

        if not self.cap.isOpened():
            print("[ERROR] Cannot open any backend")
            return False

        # Force MJPG (nếu camera hỗ trợ)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))

        # Force resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        return True

    # ============================================================
    # ĐỌC FRAME + CHUYỂN ĐÚNG ĐỊNH DẠNG RGB(dlib)
    # ============================================================
    def read_frame(self):
        if not self.cap or not self.cap.isOpened():
            return False, None

        ret, frame = self.cap.read()
        if not ret or frame is None:
            return False, None

        # ---------- FIX 1: frame dtype ----------
        if frame.dtype != np.uint8:
            frame = np.clip(frame, 0, 255).astype(np.uint8)

        # ---------- FIX 2: Chuyển YUY2 / UYVY → BGR ----------
        # (Camera rẻ tiền hoặc laptop webcam hay bị)
        if frame.ndim == 2 or (frame.ndim == 3 and frame.shape[2] == 2):
            try:
                frame = cv2.cvtColor(frame, cv2.COLOR_YUV2BGR_YUY2)
            except:
                pass

        # ---------- FIX 3: BGRA → BGR ----------
        if frame.ndim == 3 and frame.shape[2] == 4:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

        # ---------- FIX 4: Đảm bảo BGR 3 kênh ----------
        if frame.ndim == 3 and frame.shape[2] > 3:
            frame = frame[:, :, :3]

        # ---------- FIX 5: Bắt buộc CONTIGUOUS + OWNDATA ----------
        frame = np.ascontiguousarray(frame, dtype=np.uint8).copy()

        return True, frame

    # ============================================================
    # RELEASE CAMERA
    # ============================================================
    def release(self):
        if self.cap:
            self.cap.release()

    def is_opened(self):
        return (self.cap is not None) and self.cap.isOpened()
