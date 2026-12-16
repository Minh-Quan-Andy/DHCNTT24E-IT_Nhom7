import hashlib
import secrets


class PasswordHasher:
    @staticmethod
    def generate_salt(length: int = 16) -> str:
        # Tạo chuỗi salt ngẫu nhiên riêng cho từng tài khoản
        return secrets.token_hex(length)

    @staticmethod
    def hash_password(password: str, salt: str) -> str:
        # Trộn salt vào mật khẩu trước khi băm SHA-256
        combined = f"{password}{salt}".encode("utf-8")
        return hashlib.sha256(combined).hexdigest()

    @staticmethod
    def verify_password(input_password: str, stored_salt: str, stored_hash: str) -> bool:
        computed_hash = PasswordHasher.hash_password(input_password, stored_salt)
        return computed_hash == stored_hash