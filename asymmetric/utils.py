from typing import Tuple
import numpy as np


def pow_mod(x: int, n: int, m: int) -> int:
    """
    Calculate x**n mod n in logarithmic time

    Args:
        x: base
        n: exponent
        m: modulo
    Returns:
        result of exponentiation

    """
    n_tab = list(map(int, bin(n)[2:]))
    p = 1
    for b in n_tab:
        p = (p * p) % m
        if b == 1:
            p = (p * x) % m
    return p


def extended_euclidean_algorithm(r0: int, r1: int) -> Tuple[int, int, int]:
    """
    Applies Extended Euclidean algorithm for

    Args:
        r0,r1: two integers satisfying r0 > r1
    Returns:
        x,y: two elements of Galois Field such that x*r0 + y+r1 = GCD(r0,r1)
        r0: greatest common denominator (GCD) of inputs r0, r1
    """
    x = 1
    y = 0
    r = 0
    s = 1

    while r1 != 0:
        q = r0 // r1
        c = r0 % r1
        r0 = r1
        r1 = c

        tmp_r = r
        tmp_s = s
        r = (x - (q * r))
        s = (y - (q * s))
        x = tmp_r
        y = tmp_s

    return x, y, r0


def inv(x: int, n: int) -> int:
    """
    Get inverse of x modulo n using Extended Euclidean algorithm
    Assuming n have no divider
    p*x + y*n_red = 1
    for some x,y. Thus modulo n, we get an inverse
    p*x = 1

    Args:
        x: integer to invert
        n: modulo

    Returns:
        Inverse modulo n
    """
    eaa = extended_euclidean_algorithm(n, x)
    if eaa[2] == 1:
        return eaa[1] % n
    return np.nan


def check_if_prime(p: int, k: int) -> bool:
    """
    Check if may be prime using Fermat theorem a^(p-1) == 1 mod(p), for random 1<a<p.
    Args:
        p: integer to check
        k: number of trials

    Returns:
        True in p passed the test
    """
    if p == 2:
        return True
    for _ in range(k):
        a = np.random.randint(2, p)
        res = pow_mod(a, p - 1, p)
        if res != 1:
            return False
    return True


def generate_prime_number(a: int, b: int, iter_max: int=100) -> int:
    """
    Brute force generation of random prime (probably) number between a and b, using Fermat test
    Args:
        a: lower bound
        b: upper bound
        iter_max: max number of iterations
    Returns:
        candidate for a prime or -1 if none was found
    """
    for _ in range(iter_max):
        p = np.random.randint(a, b)
        if  check_if_prime(p, 20):
            return p
    return -1
