import numpy as np
from typing import Tuple
from asymmetric.utils import pow_mod, inv, generate_prime_number


class RSA:
    """
    Class representing RSA coder and decoder
    """

    def key_gen(self, a: int = 2 ** 18, b: int = 2 ** 20, standard: bool = True) -> Tuple[
        Tuple[int, int], Tuple[int, int, int]]:
        """
        Method generating private and public key for RSA based on two primes from range [a,b]

        Args:
            a: lower bound for primes used to generate RSA key
            b: upper bound for primes used to generate RSA key
            standard: flag. If true use standard public key e = (2**(2**4)) + 1, else generate key randomly

        Returns:
            (n,e): public key, where *n* is product of primes and *e* a public key such that GCD(e,phi(n)) = 1
            (p,q,d): private key, two primes and private key *d* such that d*e == 1 mod phi(n)
        """
        p = generate_prime_number(a, b)
        q = generate_prime_number(a, b)
        n = p * q
        phi = ((p - 1) * (q - 1))
        if standard:
            e = (2 ** (2 ** 4)) + 1
            d = inv(e, phi)
        else:
            d, e = np.nan, np.nan
            while np.isnan(d):
                e = np.random.randint(2, phi)
                d = inv(e, phi)
        return (n, e), (p, q, d)

    def key_gen_simple(self, a: int = 2 ** 18, b: int = 2 ** 20, standard: bool = True) -> Tuple[
        Tuple[int, int], Tuple[int, int]]:
        """
        Method generating simplified private and public key for RSA based on two primes from range [a,b]

        Args:
            a: lower bound for primes used to generate RSA key
            b: upper bound for primes used to generate RSA key
            standard: flag. If true use standard public key e = (2**(2**4)) + 1, else generate key randomly

        Returns:
            (n,e): public key, where *n* is product of primes and *e* a public key such that GCD(e,phi(n)) = 1
            (n,d): private key, where *n* is product of primes and private key *d* such that d*e == 1 mod phi(n)
        """
        public_key, private_key = self.key_gen(a, b, standard)
        return public_key, (private_key[0] * private_key[1], private_key[2])

    def decode(self, y: int, key: Tuple[int, int, int]) -> int:
        """
        Decode message y using private key, using chinese reminder theorem

        Args:
            y: message to decode
            key: private key

        Returns:
            decoded message
        """
        p, q, d = key
        d_p = d % (p - 1)
        d_q = d % (q - 1)
        q_inv = inv(q, p)

        M_p = pow_mod(y, d_p, p)
        M_q = pow_mod(y, d_q, q)

        h = (q_inv * (M_p - M_q)) % p
        return M_q + (q * h)

    def encode(self, x: int, key: Tuple[int, int]) -> int:
        """
        Encode message y using public key

        Args:
            y: message to encode
            key: public key

        Returns:
            encoded message
        """
        return pow_mod(x, key[1], key[0])

    def decode_simple(self, y: int, key: Tuple[int, int]) -> int:
        """
        Decode message y using private key in simplified way

        Args:
            y: message to decode
            key: private key

        Returns:
            decoded message
        """
        return pow_mod(y, key[1], key[0])
