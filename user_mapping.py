"""
USER MAPPING - Map tên người → user01/user02
- Người đầu tiên đăng ký → user01
- Người thứ 2 đăng ký → user02
- Chỉ hỗ trợ 2 người (fix cứng)
"""

import json
import os
from typing import Optional, Dict


class UserMapping:
    """Quản lý mapping tên người → user01/user02"""
    
    def __init__(self, mapping_file: str = "user_mapping.json"):
        """
        Khởi tạo User Mapping
        Args:
            mapping_file: File lưu mapping
        """
        self.mapping_file = mapping_file
        self.mapping: Dict[str, str] = {}  # {person_name: user_id}
        self.reverse_mapping: Dict[str, str] = {}  # {user_id: person_name}
        self.load_mapping()
    
    def load_mapping(self):
        """Load mapping từ file"""
        if os.path.exists(self.mapping_file):
            try:
                with open(self.mapping_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.mapping = data.get('mapping', {})
                    # Tạo reverse mapping
                    self.reverse_mapping = {v: k for k, v in self.mapping.items()}
                print(f"[OK] Loaded user mapping: {self.mapping}")
            except Exception as e:
                print(f"[WARN] Failed to load mapping: {e}")
                self.mapping = {}
                self.reverse_mapping = {}
        else:
            print("[INFO] No mapping file found - will create on first registration")
            self.mapping = {}
            self.reverse_mapping = {}
    
    def save_mapping(self):
        """Lưu mapping vào file"""
        try:
            data = {
                'mapping': self.mapping,
                'user01': self.reverse_mapping.get('user01', ''),
                'user02': self.reverse_mapping.get('user02', '')
            }
            with open(self.mapping_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"[OK] Saved user mapping: {self.mapping}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to save mapping: {e}")
            return False
    
    def register_person(self, person_name: str) -> Optional[str]:
        """
        Đăng ký người mới → trả về user_id (user01 hoặc user02)
        Args:
            person_name: Tên người cần đăng ký
        Returns:
            user_id: "user01" hoặc "user02", None nếu đã đủ 2 người
        """
        # Kiểm tra đã có chưa
        if person_name in self.mapping:
            return self.mapping[person_name]
        
        # Kiểm tra đã đủ 2 người chưa
        if len(self.mapping) >= 2:
            print(f"[WARN] Đã đủ 2 người! Không thể đăng ký thêm '{person_name}'")
            return None
        
        # Gán user_id theo thứ tự
        if 'user01' not in self.reverse_mapping:
            user_id = 'user01'
        elif 'user02' not in self.reverse_mapping:
            user_id = 'user02'
        else:
            return None
        
        # Lưu mapping
        self.mapping[person_name] = user_id
        self.reverse_mapping[user_id] = person_name
        self.save_mapping()
        
        print(f"[OK] Registered '{person_name}' as {user_id}")
        return user_id
    
    def get_user_id(self, person_name: str) -> Optional[str]:
        """
        Lấy user_id từ tên người
        Args:
            person_name: Tên người
        Returns:
            user_id: "user01" hoặc "user02", None nếu không tìm thấy
        """
        return self.mapping.get(person_name)
    
    def get_person_name(self, user_id: str) -> Optional[str]:
        """
        Lấy tên người từ user_id
        Args:
            user_id: "user01" hoặc "user02"
        Returns:
            person_name: Tên người, None nếu không tìm thấy
        """
        return self.reverse_mapping.get(user_id)
    
    def delete_person(self, person_name: str) -> bool:
        """
        Xóa người khỏi mapping
        Args:
            person_name: Tên người cần xóa
        Returns:
            True nếu xóa thành công
        """
        if person_name not in self.mapping:
            return False
        
        user_id = self.mapping[person_name]
        del self.mapping[person_name]
        del self.reverse_mapping[user_id]
        self.save_mapping()
        
        print(f"[OK] Deleted '{person_name}' ({user_id}) from mapping")
        return True
    
    def get_all_mappings(self) -> Dict[str, str]:
        """Lấy tất cả mappings"""
        return self.mapping.copy()
    
    def is_full(self) -> bool:
        """Kiểm tra đã đủ 2 người chưa"""
        return len(self.mapping) >= 2


# Test
if __name__ == "__main__":
    mapping = UserMapping()
    
    # Test đăng ký
    print("\n=== Test Registration ===")
    user1 = mapping.register_person("QUAN")
    print(f"QUAN → {user1}")
    
    user2 = mapping.register_person("NGUOI_2")
    print(f"NGUOI_2 → {user2}")
    
    # Test đăng ký thêm (sẽ bị từ chối)
    user3 = mapping.register_person("NGUOI_3")
    print(f"NGUOI_3 → {user3}")
    
    # Test get
    print("\n=== Test Get ===")
    print(f"QUAN → {mapping.get_user_id('QUAN')}")
    print(f"user01 → {mapping.get_person_name('user01')}")
    print(f"user02 → {mapping.get_person_name('user02')}")

