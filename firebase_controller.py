"""
FIREBASE CONTROLLER - Core Control Flow
- Python chỉ gửi active_user
- ESP32 tự mapping sang thiết bị
- Web có thể điều khiển devices trực tiếp
- Chỉ cần Firebase URL (REST API)
"""

import json
import time
import requests
from typing import Optional


class FirebaseController:
    """Quản lý giao tiếp với Firebase - Chỉ cần URL"""
    
    def __init__(self, config_file: str = "firebase_config.json"):
        """
        Khởi tạo Firebase Controller
        Args:
            config_file: File JSON chứa Firebase URL
        """
        self.config_file = config_file
        self.database_url = None
        self.initialized = False
        self.current_user = None
        
        # Load config
        try:
            with open(config_file, 'r') as f:
                self.config = json.load(f)
                # Chỉ cần database_url
                self.database_url = self.config.get('database_url', '').rstrip('/')
                
                if not self.database_url:
                    print(f"[WARN] Firebase URL not found in '{config_file}'!")
                    print("[INFO] Firebase features disabled.")
                    return
                
                self.initialized = True
                print(f"[OK] Firebase initialized - URL: {self.database_url}")
                print("[OK] Smart home features enabled!")
                
        except FileNotFoundError:
            print(f"[WARN] Firebase config file '{config_file}' not found!")
            print("[INFO] Firebase features disabled. Create firebase_config.json to enable.")
            return
        except Exception as e:
            print(f"[WARN] Failed to load Firebase config: {e}")
            print("[INFO] Continuing without Firebase...")
            self.initialized = False
    
    def _firebase_request(self, method: str, path: str, data: Optional[dict] = None) -> bool:
        """
        Gửi request đến Firebase REST API
        Args:
            method: 'GET', 'PUT', 'POST', 'PATCH', 'DELETE'
            path: Đường dẫn trong database (e.g., 'active_user')
            data: Dữ liệu cần gửi (dict)
        Returns:
            True nếu thành công
        """
        if not self.initialized:
            return False
        
        try:
            url = f"{self.database_url}/{path}.json"
            
            if method == 'PUT':
                response = requests.put(url, json=data, timeout=5)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, timeout=5)
            elif method == 'POST':
                response = requests.post(url, json=data, timeout=5)
            elif method == 'GET':
                response = requests.get(url, timeout=5)
            elif method == 'DELETE':
                response = requests.delete(url, timeout=5)
            else:
                return False
            
            response.raise_for_status()
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Firebase request failed: {e}")
            return False
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            return False
    
    def set_active_user(self, user_name: Optional[str]):
        """
        Đặt active_user (Python chỉ gửi 1 giá trị này)
        Args:
            user_name: user_id (e.g., "user01", "user02") hoặc None nếu không có ai
        """
        if not self.initialized:
            return False
        
        try:
            # Chỉ cập nhật nếu thay đổi (tránh spam)
            if user_name == self.current_user:
                return True
            
            # Gửi active_user lên Firebase
            data = {
                'name': user_name if user_name else '',
                'timestamp': time.time(),
                'updated_by': 'camera'
            }
            
            success = self._firebase_request('PUT', 'active_user', data)
            
            if success:
                self.current_user = user_name
                if user_name:
                    print(f"[OK] Active user set: {user_name}")
                else:
                    print(f"[OK] Active user cleared (no one detected)")
                return True
            else:
                return False
            
        except Exception as e:
            print(f"[ERROR] Failed to set active user: {e}")
            return False
    
    def get_devices_status(self) -> Optional[dict]:
        """
        Lấy trạng thái thiết bị (để hiển thị, không điều khiển)
        Returns:
            Dict trạng thái thiết bị hoặc None
        """
        if not self.initialized:
            return None
        
        try:
            url = f"{self.database_url}/devices.json"
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"[ERROR] Failed to get devices status: {e}")
            return None
    
    def log_check_in(self, user_id: str, person_name: str):
        """
        Log check-in (quét vào)
        Args:
            user_id: ID người dùng (user01, user02)
            person_name: Tên người
        """
        if not self.initialized:
            return False
        
        try:
            timestamp = time.time()
            log_data = {
                'user_id': user_id,
                'person_name': person_name,
                'type': 'check_in',
                'timestamp': timestamp,
                'time_str': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))
            }
            
            # Lưu log vào /attendance_logs/{user_id}
            success = self._firebase_request('POST', f'attendance_logs/{user_id}', log_data)
            
            if success:
                print(f"[✅] Check-IN: {person_name} ({user_id})")
                return True
            return False
            
        except Exception as e:
            print(f"[ERROR] Failed to log check-in: {e}")
            return False
    
    def log_check_out(self, user_id: str, person_name: str):
        """
        Log check-out (quét ra)
        Args:
            user_id: ID người dùng (user01, user02)
            person_name: Tên người
        """
        if not self.initialized:
            return False
        
        try:
            timestamp = time.time()
            log_data = {
                'user_id': user_id,
                'person_name': person_name,
                'type': 'check_out',
                'timestamp': timestamp,
                'time_str': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))
            }
            
            # Lưu log vào /attendance_logs/{user_id}
            success = self._firebase_request('POST', f'attendance_logs/{user_id}', log_data)
            
            if success:
                print(f"[🚪] Check-OUT: {person_name} ({user_id})")
                return True
            return False
            
        except Exception as e:
            print(f"[ERROR] Failed to log check-out: {e}")
            return False
    
    def get_attendance_logs(self, user_id: Optional[str] = None) -> Optional[dict]:
        """
        Lấy lịch sử check-in/check-out
        Args:
            user_id: Lấy log của user cụ thể, None = tất cả
        Returns:
            Dict log hoặc None
        """
        if not self.initialized:
            return None
        
        try:
            if user_id:
                url = f"{self.database_url}/attendance_logs/{user_id}.json"
            else:
                url = f"{self.database_url}/attendance_logs.json"
            
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"[ERROR] Failed to get attendance logs: {e}")
            return None


# Example usage
if __name__ == "__main__":
    # Test Firebase connection
    controller = FirebaseController()
    
    if controller.initialized:
        # Test: Set active user
        controller.set_active_user("user01")
        time.sleep(2)
        controller.set_active_user("user02")
        time.sleep(2)
        controller.set_active_user(None)  # Clear when no one detected
