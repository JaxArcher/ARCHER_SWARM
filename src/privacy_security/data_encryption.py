"""
Data Encryption for ARCHER SWARM 2.0

Provides encryption and decryption capabilities for sensitive data.
"""

import logging
import os
import json
from typing import Dict, Any, Optional, Union, List
from pathlib import Path
import hashlib
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64

logger = logging.getLogger(__name__)


class DataEncryptor:
    """
    Handles encryption and decryption of sensitive data for ARCHER.
    
    This class provides:
    - Symmetric encryption using Fernet
    - Key derivation from passwords
    - File encryption/decryption
    - Data integrity verification
    """
    
    def __init__(self, encryption_key: Optional[str] = None, key_file: Optional[Path] = None):
        """
        Initialize the DataEncryptor.
        
        Args:
            encryption_key: Optional encryption key (if not provided, will generate or load)
            key_file: Path to file containing encryption key
        """
        self.key_file = key_file or Path("config/encryption_key.key")
        self.encryption_key = None
        
        # Try to load or generate encryption key
        if encryption_key:
            self.encryption_key = self._validate_key(encryption_key)
        else:
            self._load_or_generate_key()
        
        logger.info("DataEncryptor initialized")
    
    def _validate_key(self, key: str) -> bytes:
        """Validate that a key is valid for Fernet encryption."""
        try:
            # Fernet requires 32 url-safe base64-encoded bytes
            if isinstance(key, str):
                key = key.encode('utf-8')
            
            # Try to create a Fernet instance to validate
            Fernet(key)
            return key
        except Exception as e:
            logger.error(f"Invalid encryption key: {e}")
            raise ValueError("Invalid encryption key")
    
    def _load_or_generate_key(self) -> None:
        """Load encryption key from file or generate a new one."""
        if self.key_file.exists():
            try:
                with open(self.key_file, "rb") as f:
                    key = f.read().strip()
                    if key:
                        self.encryption_key = self._validate_key(key)
                        logger.info("Loaded encryption key from file")
                        return
            except Exception as e:
                logger.warning(f"Failed to load encryption key: {e}")
        
        # Generate new key if not loaded
        self.encryption_key = Fernet.generate_key()
        self._save_key()
        logger.info("Generated new encryption key")
    
    def _save_key(self) -> None:
        """Save encryption key to file."""
        try:
            self.key_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.key_file, "wb") as f:
                f.write(self.encryption_key)
            # Set restrictive permissions
            os.chmod(self.key_file, 0o600)
            logger.debug(f"Encryption key saved to {self.key_file}")
        except Exception as e:
            logger.error(f"Failed to save encryption key: {e}")
    
    def encrypt_data(self, data: Union[str, bytes, Dict, List]) -> str:
        """
        Encrypt data using Fernet symmetric encryption.
        
        Args:
            data: Data to encrypt (string, bytes, dict, or list)
            
        Returns:
            Encrypted data as base64 string
        """
        if not self.encryption_key:
            raise RuntimeError("Encryption key not available")
        
        # Convert data to JSON string if it's a dict or list
        if isinstance(data, (dict, list)):
            data_str = json.dumps(data)
            data_bytes = data_str.encode('utf-8')
        elif isinstance(data, str):
            data_bytes = data.encode('utf-8')
        elif isinstance(data, bytes):
            data_bytes = data
        else:
            raise ValueError("Unsupported data type for encryption")
        
        try:
            fernet = Fernet(self.encryption_key)
            encrypted = fernet.encrypt(data_bytes)
            return encrypted.decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: Union[str, bytes]) -> Union[str, Dict, List]:
        """
        Decrypt data using Fernet symmetric encryption.
        
        Args:
            encrypted_data: Encrypted data as base64 string or bytes
            
        Returns:
            Decrypted data (attempts to parse as JSON if possible)
        """
        if not self.encryption_key:
            raise RuntimeError("Encryption key not available")
        
        # Convert to bytes if it's a string
        if isinstance(encrypted_data, str):
            encrypted_bytes = encrypted_data.encode('utf-8')
        else:
            encrypted_bytes = encrypted_data
        
        try:
            fernet = Fernet(self.encryption_key)
            decrypted_bytes = fernet.decrypt(encrypted_bytes)
            decrypted_str = decrypted_bytes.decode('utf-8')
            
            # Try to parse as JSON
            try:
                return json.loads(decrypted_str)
            except json.JSONDecodeError:
                return decrypted_str
                
        except InvalidToken:
            logger.error("Invalid or corrupted encrypted data")
            raise ValueError("Invalid or corrupted encrypted data")
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_file(self, file_path: Path, output_path: Optional[Path] = None) -> Path:
        """
        Encrypt a file.
        
        Args:
            file_path: Path to file to encrypt
            output_path: Optional output path (default: input_path.enc)
            
        Returns:
            Path to encrypted file
        """
        if not self.encryption_key:
            raise RuntimeError("Encryption key not available")
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if output_path is None:
            output_path = file_path.with_suffix(file_path.suffix + ".enc")
        
        try:
            with open(file_path, "rb") as f:
                file_data = f.read()
            
            encrypted_data = self.encrypt_data(file_data)
            
            with open(output_path, "w") as f:
                f.write(encrypted_data)
            
            logger.info(f"File encrypted: {file_path} -> {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"File encryption failed: {e}")
            raise
    
    def decrypt_file(self, encrypted_file_path: Path, output_path: Optional[Path] = None) -> Path:
        """
        Decrypt a file.
        
        Args:
            encrypted_file_path: Path to encrypted file
            output_path: Optional output path (default: remove .enc suffix)
            
        Returns:
            Path to decrypted file
        """
        if not self.encryption_key:
            raise RuntimeError("Encryption key not available")
        
        if not encrypted_file_path.exists():
            raise FileNotFoundError(f"Encrypted file not found: {encrypted_file_path}")
        
        if output_path is None:
            # Remove .enc suffix if present
            if encrypted_file_path.suffix == ".enc":
                output_path = encrypted_file_path.with_suffix("")
            else:
                output_path = encrypted_file_path.with_suffix(".dec")
        
        try:
            with open(encrypted_file_path, "r") as f:
                encrypted_data = f.read()
            
            decrypted_data = self.decrypt_data(encrypted_data)
            
            # Ensure decrypted_data is bytes for file writing
            if isinstance(decrypted_data, str):
                decrypted_bytes = decrypted_data.encode('utf-8')
            elif isinstance(decrypted_data, (dict, list)):
                decrypted_bytes = json.dumps(decrypted_data).encode('utf-8')
            else:
                decrypted_bytes = decrypted_data
            
            with open(output_path, "wb") as f:
                f.write(decrypted_bytes)
            
            logger.info(f"File decrypted: {encrypted_file_path} -> {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"File decryption failed: {e}")
            raise
    
    def derive_key_from_password(self, password: str, salt: Optional[bytes] = None) -> bytes:
        """
        Derive an encryption key from a password using PBKDF2.
        
        Args:
            password: Password to derive key from
            salt: Optional salt (random salt generated if not provided)
            
        Returns:
            Derived encryption key
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,  # 32 bytes = 256 bits for Fernet
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = kdf.derive(password.encode('utf-8'))
        return base64.urlsafe_b64encode(key)
    
    def change_encryption_key(self, new_key: Optional[str] = None) -> None:
        """
        Change the encryption key.
        
        Args:
            new_key: Optional new key (random key generated if not provided)
        """
        if new_key:
            self.encryption_key = self._validate_key(new_key)
        else:
            self.encryption_key = Fernet.generate_key()
        
        self._save_key()
        logger.info("Encryption key changed")
    
    def get_key_fingerprint(self) -> str:
        """
        Get a fingerprint of the current encryption key for identification.
        
        Returns:
            SHA256 fingerprint of the key
        """
        if not self.encryption_key:
            raise RuntimeError("Encryption key not available")
        
        if isinstance(self.encryption_key, str):
            key_bytes = self.encryption_key.encode('utf-8')
        else:
            key_bytes = self.encryption_key
        
        fingerprint = hashlib.sha256(key_bytes).hexdigest()
        return fingerprint
    
    def verify_data_integrity(self, encrypted_data: str) -> bool:
        """
        Verify that encrypted data is valid and not corrupted.
        
        Args:
            encrypted_data: Encrypted data to verify
            
        Returns:
            True if data appears valid, False otherwise
        """
        try:
            if not self.encryption_key:
                return False
            
            # Try to decrypt a small portion to verify format
            if isinstance(encrypted_data, str):
                encrypted_bytes = encrypted_data.encode('utf-8')
            else:
                encrypted_bytes = encrypted_data
            
            # Check if it starts with the Fernet format
            if not encrypted_bytes.startswith(b'gAAAAAB'):
                return False
            
            # Try to decrypt (this will fail if corrupted)
            fernet = Fernet(self.encryption_key)
            fernet.decrypt(encrypted_bytes[:50])  # Just check the beginning
            return True
            
        except Exception:
            return False


# Global data encryptor instance
data_encryptor = DataEncryptor()


def get_data_encryptor() -> DataEncryptor:
    """Get the global data encryptor instance."""
    return data_encryptor