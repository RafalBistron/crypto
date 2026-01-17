import hashlib
from asymmetric.rsa import RSA
from typing import Callable, Union, Tuple


def _sha256_short(message: Union[str, bytes]) -> str:
    """Create short Hash of length 2 hex by taking part of SHA256 Hash.

    Args:
        message: sting or bytes to Hash

    Returns:
        Short hexadecimal Hash.
    """
    m = hashlib.sha256()
    if isinstance(message, str):
        m.update(message.encode('utf-8'))
    elif isinstance(message, bytes):
        m.update(message)
    else:
        raise TypeError("Message must be a string or bytes.")
    return m.hexdigest()[:2]


def _dynamic_hash(hash_algo: str, message: Union[str, bytes]) -> str:
    """
    Creates and executes a Hash function based on the algorithm name from hashlib.

    Args:
        hash_algo: The name of the hashing algorithm (e.g., 'sha256', 'md5').
        message: The input message (string or bytes).

    Returns:
        The full hexadecimal digest of the Hash.
    """
    try:
        hash_func = getattr(hashlib, hash_algo)
        m = hash_func()
    except AttributeError:
        raise ValueError(f"Unknown Hash algorithm: {hash_algo}")

    # Ensure input is bytes for hashing
    if isinstance(message, str):
        m.update(message.encode('utf-8'))
    elif isinstance(message, bytes):
        m.update(message)
    else:
        raise TypeError("Message must be a string or bytes.")

    return m.hexdigest()


# --- Main Application Class ---

class HashApplications:
    """
    A class for cryptographic utilities focusing on hashing-related
    operations like collision finding, HMAC, and digital signing.

    Attributes:
        _hash_algo_name: Hash function used in this instance of teh class
    """

    def __init__(self, hash_function: Union[str, Callable[[Union[str, bytes]], str]] = 'sha256_short'):
        """
        Initializes the HashApplications instance with a Hash function.

        Args:
            hash_function: Can be 'sha256_short', a standard hashlib algorithm name (e.g., 'sha256', 'md5'),
                           or a custom callable function that takes bytes/str and returns a Hash string.
        """
        self._hash_algo_name = ''
        if isinstance(hash_function, str):
            if hash_function == 'sha256_short':
                self.hash_func = _sha256_short
                self._hash_algo_name = hash_function
            else:
                self._hash_algo_name = hash_function.lower()
                # Define a lambda that uses _dynamic_hash with the specified algorithm name
                self.hash_func = lambda msg: _dynamic_hash(self._hash_algo_name, msg)
        elif callable(hash_function):
            self.hash_func = hash_function
        else:
            raise TypeError("hash_function must be a string (algorithm name) or callable.")

    def find_collision(self, starting_message: Union[str, bytes] = "16", max_steps: int = 10 ** 6) -> Tuple[str, str]:
        """
        Finds collisions (two different messages with the same Hash) using the
        Floyd's cycle-finding algorithm (similar to Pollard's rho) on the Hash chain.

        Args:
            starting_message: Starting point for the chain.
            max_steps: Maximum number of steps before giving up.

        Returns:
            A tuple of two messages (Hash values) that collide
        """
        tortoise = self.hash_func(starting_message)
        hare = self.hash_func(self.hash_func(starting_message))

        #Find a meeting point (within the cycle)
        for _ in range(max_steps):
            tortoise = self.hash_func(tortoise)
            hare = self.hash_func(self.hash_func(hare))
            if tortoise == hare:
                break
        if tortoise != hare:
            raise Exception("bad luck: Cycle not found within max_steps")

        # Reset one pointer to the start of the chain (the result of the first Hash)
        collision_start = self.hash_func(starting_message)
        tortoise = self.hash_func(tortoise)
        prev_collision_start, prev_tortoise = collision_start, tortoise

        # Find the collision point (the start of the cycle)
        for i in range(max_steps):
            prev_collision_start, prev_tortoise = collision_start, tortoise

            collision_start = self.hash_func(collision_start)
            tortoise = self.hash_func(tortoise)

        if collision_start != tortoise:
                raise Exception("bad luck: Collision point not found within max_steps")


        return prev_collision_start, prev_tortoise

    def hmac(self, key: Union[str, bytes], message: Union[str, bytes]) -> str:
        """
        Generates HMAC (Hash-based Message Authentication Code).

        Args:
            key: The secret key (bytes or hex string).
            message: The message to be authenticated (bytes or string).

        Returns:
            The hexadecimal digest of the HMAC.
        """
        mask = (256**8 -1)//(256 - 1)
        ipad = '{0:64b}'.format((54*mask)^int(key, base=16))
        opad = '{0:64b}'.format((92*mask)^int(key, base=16))
        return self.hash_func(opad + self.hash_func(ipad + message))

    def sign(self, message: Union[str, bytes], private_key: Tuple[int, int]) -> str:
        """
        Creates a digital signature for the message using the Hash and an RSA private key.

        Args:
            message: The message to sign.
            private_key: The RSA private key (d, n).

        Returns:
            The hexadecimal representation of the signature.
        """
        # Hash the message
        hash_digest = self.hash_func(message)

        # Convert Hash to integer
        if isinstance(hash_digest, str):
            hash_digest = int(hash_digest, base=16)

            # Sign the Hash using the RSA private key (Decryption is used for signing)
        rsa = RSA()
        signature_int = rsa.decode(hash_digest, private_key)

        return hex(signature_int)

    def verify_signature(self, message: Union[str, bytes], signature: str, public_key: Tuple[int, int]) -> bool:
        """
        Verifies a digital signature for the message using the Hash and an RSA public key.

        Args:
            message: The original message.
            signature: The signature string (hex).
            public_key: The RSA public key (e, n).

        Returns:
            True if the signature is valid, False otherwise.
        """
        expected_hash_digest = self.hash_func(message)

        if isinstance(expected_hash_digest, str):
            expected_hash_digest = int(expected_hash_digest, base=16)

        signature_int = int(signature, base=16)

        rsa = RSA()
        decrypted_hash_int = rsa.encode(signature_int, public_key)

        return expected_hash_digest == decrypted_hash_int

