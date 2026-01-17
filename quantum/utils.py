import numpy as np
from typing import Tuple, Iterable


def is_power(n: int) -> Tuple[int,int]:
    """
    Check if input is a power of some integer

    Args:
        n: number to be checked
    Return:
        If n is a power of some number return tuple 'root' and smallest 'power' such that root**power = n. Otherwise returns (1, -1)
    """
    for power in range(2, int(np.log(n))+2):
        root = n**(1/power)
        if np.abs(root - int(root)) < 1e-8:
            if int(root)**power == n:
                return int(root), power
    return 1, -1


def get_greatest_common_divisor(r0: int, r1: int) -> int:
    """
    Finds Greater common denominator using Extended Euclideal algorithm

    Args:
        r0,r1: two integers
    Returns:
        r0: greatest common denominator (GCD) of inputs r0, r1
    """
    if r0 < r1:
        r0, r1 = r1, r0

    while r1 != 0:
        tmp = r0 % r1
        r0 = r1
        r1 = tmp

    return r0 


def get_least_common_multiple(numbers: Iterable[int]) -> int:
    """
    Finds lest common multiple of the collection of 'numbers'

    Args:
        numbers: iterable collection of integers

    Returns:
        Lest common denominator
    """
    lcm = 1
    for number in numbers:
        gcd = get_greatest_common_divisor(number, lcm)
        lcm = lcm * number // gcd
    return lcm


def represent_rational_as_fraction(x: float, max_steps: int = 12) -> Tuple[int,int]:
    """
    Represent rational number 'x' as fraction using the continuous fraction algorithm.

    Args:
        x: rational number representing the fraction
        max_steps: maximal number of steps to perform in continuous fraction algorithm

    Returns:
       Pair of integers representing nominator and denominator
    """

    # continuous fraction algorithm
    a_list = [int(x)]
    while np.abs(x - a_list[-1]) > 1e-6 and len(a_list) < max_steps:
        x = 1 / (x - a_list[-1])
        a_list.append(int(x))

    if len(a_list) == 1:
        return a_list[0], 1

    # combining continuous fraction into simple fraction
    nominator = 1
    denominator = a_list[-1]
    for a in a_list[-2:0:-1]:
        nominator, denominator = denominator, a * denominator + nominator

    nominator += a_list[0]*denominator

    return int(nominator), int(denominator)
